"""
CurriculumGPT - an on-device question-answering assistant.

Pipeline:  PDF  ->  page-tagged chunks  ->  BM25 search  ->  local LLM (Ollama)  ->  answer + page citations
Nothing leaves the laptop: the PDF, the index and the model all live on this machine.
"""
import json, math, os, re, time
from collections import Counter

import pymupdf          # PDF text extraction
import requests         # talks to the local Ollama server on localhost:11434

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_PDF = os.path.join(ROOT, "data", "aicte_aids_curriculum.pdf")
OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434")
DEFAULT_MODEL = os.environ.get("RAG_MODEL", "llama3.2:3b")

# The running header printed on every page of the AICTE PDF. It carries no information,
# and because it contains the words "Artificial Intelligence" it would match almost every query.
HEADER = re.compile(r"AICTE Model Curriculum for UG Degree Course in Computer Science and Engineering\s*"
                    r"\(Artificial Intelligence and Data Science \(AI&DS\)\)\s*\d*", re.I)
STOP = set("""a an the of and or to in on for is are was were be by with as at from that this these those it its
what which who whom how many much does do did can could should would will shall into than then there their
about under over per each any all also not no yes i we you they he she course courses""".split())


def tokenize(text):
    return [w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP and len(w) > 1]


# ---------------------------------------------------------------- 1. Ingest
def load_pages(pdf_path=DEFAULT_PDF):
    """Return [(page_number, clean_text)], with page numbers as the PDF viewer shows them (1-based)."""
    doc = pymupdf.open(pdf_path)
    pages = []
    for i, page in enumerate(doc):
        t = HEADER.sub(" ", page.get_text())
        t = re.sub(r"[\u2022\u25cf\uf0b7\ufffd]", " ", t)      # bullets / broken glyphs
        t = re.sub(r"\s+", " ", t).strip()
        if len(t) > 30:
            pages.append((i + 1, t))
    return pages


def chunk_pages(pages, chunk_words=180, overlap=40):
    """Split each page into overlapping word windows. Every chunk remembers its page, so we can cite it."""
    chunks = []
    for page_no, text in pages:
        words = text.split()
        step = max(1, chunk_words - overlap)
        for start in range(0, max(1, len(words)), step):
            piece = words[start:start + chunk_words]
            if len(piece) < 15 and start > 0:
                break
            chunks.append({"id": len(chunks), "page": page_no, "text": " ".join(piece)})
            if start + chunk_words >= len(words):
                break
    return chunks


# ---------------------------------------------------------------- 2. Retrieve (BM25)
class BM25:
    def __init__(self, chunks, k1=1.5, b=0.75):
        self.chunks, self.k1, self.b = chunks, k1, b
        self.docs = [Counter(tokenize(c["text"])) for c in chunks]
        self.lens = [sum(d.values()) for d in self.docs]
        self.avg = sum(self.lens) / len(self.lens)
        df = Counter(w for d in self.docs for w in d)
        n = len(self.docs)
        self.idf = {w: math.log(1 + (n - f + 0.5) / (f + 0.5)) for w, f in df.items()}

    def search(self, query, k=4):
        q = tokenize(query)
        scores = []
        for i, d in enumerate(self.docs):
            s = 0.0
            for w in q:
                if w in d:
                    tf = d[w]
                    s += self.idf[w] * tf * (self.k1 + 1) / (tf + self.k1 * (1 - self.b + self.b * self.lens[i] / self.avg))
            scores.append(s)
        top = sorted(range(len(scores)), key=lambda i: -scores[i])[:k]
        return [dict(self.chunks[i], score=round(scores[i], 2)) for i in top if scores[i] > 0]


# ---------------------------------------------------------------- 3. Generate (local LLM)
PROMPT = """You are CurriculumGPT. Answer the QUESTION using ONLY the CONTEXT passages from the AICTE
B.Tech AI & Data Science model curriculum. Rules:
- If the answer is not clearly in the context, reply exactly: NOT IN DOCUMENT
- Keep the answer short (1-3 sentences). Copy course codes, numbers and names exactly as written.
- End with the page you used, like (page 26).

CONTEXT:
{context}

QUESTION: {question}
ANSWER:"""


def ask_llm(prompt, model=DEFAULT_MODEL):
    r = requests.post(f"{OLLAMA_URL}/api/generate", timeout=600, json={
        "model": model, "prompt": prompt, "stream": False,
        "options": {"temperature": 0, "num_ctx": 4096, "seed": 7}})
    r.raise_for_status()
    return r.json()["response"].strip()


class Assistant:
    def __init__(self, pdf_path=DEFAULT_PDF, model=DEFAULT_MODEL, chunk_words=180, overlap=40, top_k=4):
        self.model, self.top_k = model, top_k
        self.pages = load_pages(pdf_path)
        self.chunks = chunk_pages(self.pages, chunk_words, overlap)
        self.index = BM25(self.chunks)

    def answer(self, question):
        t0 = time.time()
        hits = self.index.search(question, self.top_k)
        context = "\n\n".join(f"[page {h['page']}] {h['text']}" for h in hits)
        reply = ask_llm(PROMPT.format(context=context, question=question), self.model) if hits else "NOT IN DOCUMENT"
        # a refusal = the model says NOT IN DOCUMENT and adds (almost) nothing else.
        # "NOT IN DOCUMENT ... Page 21: FR means..." still counts as an answer and is judged on its content.
        rest = re.sub(r"not in document", "", reply, flags=re.I).strip(" .\n()")
        refused = "NOT IN DOCUMENT" in reply.upper() and len(rest) < 25
        return {
            "question": question,
            "answer": reply,
            "refused": refused,
            "sources": [{"page": h["page"], "score": h["score"], "passage": h["text"][:300]} for h in hits],
            "seconds": round(time.time() - t0, 2),
        }
