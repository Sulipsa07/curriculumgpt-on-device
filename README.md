# CurriculumGPT: an on-device AI assistant for the AICTE B.Tech AI & Data Science curriculum

Ask questions about the 157-page **AICTE Model Curriculum for B.Tech CSE (AI & Data Science), 2021**.
Every answer shows **the page and passage it came from**, and the assistant says **NOT IN DOCUMENT** instead of guessing.
**Everything runs on your laptop**: there is no paid API and no cloud model, and it keeps working with Wi-Fi off.

*Reducate.ai AI & Data Science Intern assignment: Sulipsa Das, Hyderabad*

---

## Run it in under 10 minutes (Windows, macOS or Linux)

**1. Install Ollama** (the free local model runner): https://ollama.com/download

**2. Download the model** (2.0 GB, one time only):
```
ollama pull llama3.2:3b
```

**3. Get the code and install 4 small Python packages** (Python 3.9+):
```
git clone https://github.com/Sulipsa07/curriculumgpt-on-device.git
cd curriculumgpt-on-device
pip install -r requirements.txt
```
The PDF is already in `data/`. Its source is https://aicte.gov.in/sites/default/files/CS%20(AIDS).pdf

**4. Ask a question**
```
python ask.py "How many total credits does the B.Tech AI&DS program have?"
```
or open the web page:
```
python app.py        # then open http://localhost:8501
```

**5. Re-run the full evaluation** (optional, about 10-20 minutes on a CPU):
```
python eval/run_eval.py --model llama3.2:1b --tag A_llama3.2-1b
python eval/run_eval.py --model llama3.2:3b --tag B_llama3.2-3b
python make_sheets.py
```

> Using a smaller laptop? Run `ollama pull llama3.2:1b` and set the environment variable `RAG_MODEL=llama3.2:1b`.

---

## How it works

```
PDF (157 pages) -> clean text per page -> 180-word chunks with 40-word overlap (each chunk keeps its page number)
      -> BM25 keyword search picks the top 4 chunks -> Llama 3.2 3B in Ollama answers ONLY from them
      -> answer + page numbers + the exact passages
```

| Part | Choice | Why |
|---|---|---|
| Model | **Llama 3.2 3B Instruct** (Meta, open weights, 3.2B parameters, 4-bit quantised GGUF via Ollama) | Under 4B parameters, runs on a CPU-only laptop, and is good at following instructions |
| Retrieval | **BM25** (written from scratch in `assistant/rag.py`, about 30 lines) | The curriculum is full of exact terms (course codes such as PC208, "credits", "Semester V"), which keyword search matches precisely. It needs no embedding model, adds no download, and every score can be explained. |
| Cleaning | Removes the running header printed on all 157 pages | The header contains "Artificial Intelligence and Data Science", so it would otherwise match every query |
| Prompt | "Use ONLY the context; otherwise reply NOT IN DOCUMENT; cite the page" with temperature 0 | Fewer made-up answers, and repeatable results |

## Files
```
assistant/rag.py            ingest + chunk + BM25 + local LLM
ask.py                      command-line assistant
app.py                      local web page used in the demo video
eval/questions.json         the 25 test questions (10 easy, 10 hard, 5 not in the document) with expected facts and pages
eval/run_eval.py            runs them, scores automatically, measures time and RAM
eval/results/*.json         raw results of every run
Evaluation_Sheet.xlsx       all 25 questions, answers and scores + the before/after table
universities/               Part C data (NIRF 2025) + scoring script
University_Scoring_Sheet.xlsx
docs/                       evaluation report, university write-up, one-page note, video scripts
```

## Results (25 questions, CPU-only laptop): full details in `docs/Evaluation_Report.md`

| | Llama 3.2 1B (before) | **Llama 3.2 3B (after, default)** |
|---|---|---|
| Accuracy | 60% | **80%** |
| Hallucinations | 7 / 25 (28%) | **1 / 25 (4%)** |
| Trick questions correctly refused | 4 / 5 | **5 / 5** |
| Avg response time | 25.1 s | 46.1 s |
| Peak RAM (model runner) | 1.7 GB | 2.3 GB |

**Built with:** Ollama, Llama 3.2, Python (PyMuPDF, requests, psutil). AI assistance: Claude helped write and debug the code and docs; every number here was produced by running the code.
