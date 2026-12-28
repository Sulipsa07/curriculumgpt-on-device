# Part B - Evaluation report: CurriculumGPT

**Document:** AICTE Model Curriculum, B.Tech CSE (AI & Data Science), 2021. It is 157 pages (121 have text).
**Test set:** 25 questions I wrote myself: **10 easy, 10 hard, 5 not in the document** (`eval/questions.json`).
**Machine:** an ordinary laptop with 8 logical CPUs, 7.7 GB RAM and **no GPU**. The model ran on the CPU.
**Scoring** is automatic and repeatable (`eval/run_eval.py`). Every answer is in `Evaluation_Sheet.xlsx`, and I also read each one by hand.

## Results: before and after changing one thing (the model)

Everything else was kept the same: BM25 retrieval, 180-word chunks with 40-word overlap, top 4 chunks, the same prompt, temperature 0.

| Metric | **A: Llama 3.2 1B** (before) | **B: Llama 3.2 3B** (after) |
|---|---|---|
| Overall accuracy (25 q) | 60% | **80%** |
| Easy (10) | 40% | **80%** |
| Hard (10) | 70% | 70% |
| Not in document: correctly refused (5) | 80% (4/5) | **100% (5/5)** |
| **Hallucinations**: made something up | 7 of 25 (28%) | **1 of 25 (4%)** |
| Missed: refused although the answer was there | 3 | 4 |
| Retrieval hit rate (right page among the 4 shown) | 90% | 90% |
| Average response time | **25.1 s** | 46.1 s |
| Slowest answer | 39.6 s | 85.0 s |
| Peak RAM of the model runner | **1.7 GB** | 2.3 GB |
| Model download size | 1.3 GB | 2.0 GB |

**What the change did:** the 3B model is **7x less likely to make things up** (7 hallucinations down to 1) and much better at copying exact codes and numbers. In exchange it is about **1.8x slower** and uses about **0.6 GB more RAM**.
The 3B model's mistakes are mostly *safe* ones: it says "NOT IN DOCUMENT" when unsure, rather than inventing an answer. For a university, a safe refusal is much better than a confident wrong answer, so **3B is the default**.
Retrieval stayed at 90% in both runs, so it was the model, not the search, that made the difference.

## The three worst failures (3B) and what I would fix next

**1. Wrong course code (E2): "What is the course code of Machine Learning?" -> "PC210" (correct: PC208). This was the only hallucination.**
*Why:* BM25 did not retrieve the course table on page 18. It found page 96, where the end of the ML syllabus is followed straight away by the heading "Course Code: PC210, Architecture for Management of Large Datasets", and the model took the nearest code.
*Fix:* chunk the syllabus by course (split at every "Course Code:") so each chunk holds exactly one course with its own code. Also parse the course tables into a small lookup (code -> title, semester, credits) and answer such questions straight from it.

**2. Missed an easy fact (H2): "Total credits in Semester V?" -> "NOT IN DOCUMENT" (correct: 22, page 26).**
*Why:* this is a bug I found in my own tokenizer. It drops one-letter words, so the Roman numeral **"V" in "Semester V" is thrown away** and the query becomes just "total credits semester". That matches many pages, and page 26 was not in the top 4.
*Fix:* keep Roman numerals, mapping "Semester V" to the token `sem5`, and add "semester 5" / "fifth semester" as synonyms. This is a five-line change.

**3. Over-cautious refusals even when the right page was retrieved (H1, H8, E5).**
*Example:* "Which IoT protocols are listed?" returned pages 104 and 105, which contain "HTTP, CoAP, MQTT, AMQP, 6LoWPAN", but the 3B model still said NOT IN DOCUMENT.
*Why:* the strict "say NOT IN DOCUMENT if unsure" rule made the model too cautious when the evidence was in a long or noisy chunk.
*Fix:* (a) add a short worked example to the prompt showing an answer taken from a list; (b) re-rank the top 8 chunks and pass only the best 2 (less noise); (c) add a second pass: if the model refuses but the BM25 score is high, ask it to quote the relevant sentence first and then answer.

## An honest finding about the document itself
The source contradicts itself. The **Project II** credits are **7 in the table on page 19** but **7.5 on page 125**. The Program Core total is **55 in one header and 54 in the totals row** (pages 17-18). Both models quoted the 7.5 figure correctly with its page, so I accept either value.
This is exactly why showing the source page matters: a human can see the conflict instead of trusting one number blindly.

## Limits of this evaluation
- 25 questions is a small test set; one question is worth 4 percentage points.
- Keyword scoring can be fooled. I checked every verdict by hand, and the sheet shows the full answer next to each verdict.
- The timings are from a CPU-only laptop. On an Apple M-series or any laptop with a GPU, the same models typically answer several times faster.
