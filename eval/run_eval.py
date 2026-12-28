"""Run the 25-question test set and write honest metrics.

    python eval/run_eval.py --model llama3.2:1b --tag A_1b
    python eval/run_eval.py --model llama3.2:3b --tag B_3b

Scoring rules (automatic, so anyone can re-run them):
  * answerable question  -> CORRECT if every required fact appears in the answer and the model did not refuse
  * not-in-document      -> CORRECT if the model replied NOT IN DOCUMENT
  * HALLUCINATION        -> the model gave an answer that is wrong (answerable) or invented one (not-in-document)
  * MISSED               -> the model refused although the answer is in the document (safe, but unhelpful)
  * retrieval hit        -> one of the correct pages was in the passages shown to the model
"""
import argparse, json, os, re, sys, threading, time
import psutil

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "assistant"))
from rag import Assistant


def norm(text):
    # keep decimals like 7.5 together, drop sentence-ending dots
    t = re.sub(r"[^a-z0-9.+]+", " ", text.lower())
    return " " + " ".join(w.strip(".") for w in t.split()) + " "


def has(answer, alternatives):
    """Short facts (numbers, 'v', 'r', 'aes') must match as whole words, so '7' does not match '7.5'.
    Longer phrases may match as a prefix, so 'week' matches 'weeks' and 'random forest' matches 'random forests'."""
    a = norm(answer)
    for alt in alternatives:
        n = norm(alt).strip()
        short = len(n) <= 3 or n.replace(".", "").isdigit()
        if short and (" " + n + " ") in a:
            return True
        if not short and (" " + n) in a:
            return True
    return False


def ollama_rss_mb():
    total = 0
    for p in psutil.process_iter(["name"]):
        try:
            name = (p.info["name"] or "").lower()
            if "ollama" in name or "llama-server" in name or "llama_server" in name:
                total += p.memory_info().rss
        except psutil.Error:
            pass
    return total / 2**20


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="llama3.2:3b")
    ap.add_argument("--chunk", type=int, default=180)
    ap.add_argument("--overlap", type=int, default=40)
    ap.add_argument("--k", type=int, default=4)
    ap.add_argument("--tag", required=True)
    a = ap.parse_args()

    qs = json.load(open(os.path.join(HERE, "questions.json"), encoding="utf-8"))
    bot = Assistant(model=a.model, chunk_words=a.chunk, overlap=a.overlap, top_k=a.k)
    bot.answer("warm up: how many credits?")            # load the model once so timing is fair

    peak = {"ollama": 0.0, "python": 0.0}
    stop = False
    def sampler():
        me = psutil.Process()
        while not stop:
            peak["ollama"] = max(peak["ollama"], ollama_rss_mb())
            peak["python"] = max(peak["python"], me.memory_info().rss / 2**20)
            time.sleep(0.5)
    th = threading.Thread(target=sampler, daemon=True); th.start()

    rows = []
    for item in qs:
        r = bot.answer(item["q"])
        pages = [s["page"] for s in r["sources"]]
        if item["level"] == "not_in_doc":
            verdict = "CORRECT" if r["refused"] else "HALLUCINATION"
            hit = None
        else:
            hit = any(p in item["pages"] for p in pages)
            if r["refused"]:
                verdict = "MISSED"
            elif all(has(r["answer"], alts) for alts in item["must"]):
                verdict = "CORRECT"
            else:
                verdict = "HALLUCINATION"
        rows.append({"id": item["id"], "level": item["level"], "question": item["q"],
                     "expected_facts": " AND ".join("/".join(m) for m in item["must"]) or "NOT IN DOCUMENT",
                     "gold_pages": item["pages"], "answer": r["answer"], "pages_shown": pages,
                     "retrieval_hit": hit, "verdict": verdict, "score": 1 if verdict == "CORRECT" else 0,
                     "seconds": r["seconds"]})
        print(f"{item['id']:>4} {verdict:13} {r['seconds']:6.1f}s  {r['answer'][:90]!r}", flush=True)
    stop = True; th.join()

    def acc(level=None):
        sel = [x for x in rows if level is None or x["level"] == level]
        return round(100 * sum(x["score"] for x in sel) / len(sel), 1)
    answerable = [x for x in rows if x["level"] != "not_in_doc"]
    summary = {
        "tag": a.tag, "model": a.model, "chunk_words": a.chunk, "overlap": a.overlap, "top_k": a.k,
        "accuracy_overall_%": acc(), "accuracy_easy_%": acc("easy"), "accuracy_hard_%": acc("hard"),
        "accuracy_not_in_doc_%": acc("not_in_doc"),
        "hallucinations": sum(x["verdict"] == "HALLUCINATION" for x in rows),
        "hallucination_rate_%": round(100 * sum(x["verdict"] == "HALLUCINATION" for x in rows) / len(rows), 1),
        "missed_refusals": sum(x["verdict"] == "MISSED" for x in rows),
        "retrieval_hit_rate_%": round(100 * sum(bool(x["retrieval_hit"]) for x in answerable) / len(answerable), 1),
        "avg_response_s": round(sum(x["seconds"] for x in rows) / len(rows), 2),
        "max_response_s": max(x["seconds"] for x in rows),
        "peak_ollama_ram_mb": round(peak["ollama"]), "peak_python_ram_mb": round(peak["python"]),
        "machine": f"{psutil.cpu_count(logical=True)} logical CPUs, {round(psutil.virtual_memory().total/2**30,1)} GB RAM, CPU only",
    }
    out = os.path.join(HERE, "results", a.tag)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    json.dump({"summary": summary, "rows": rows}, open(out + ".json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
