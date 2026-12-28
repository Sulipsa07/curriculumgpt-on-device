# One-page note: tools, time and week one with you
**Sulipsa Das | AI & Data Science Intern | Hyderabad | sulipsadas098@gmail.com | github.com/Sulipsa07**

## What I made (in four lines)
CurriculumGPT is a question-answering assistant over the 157-page AICTE B.Tech AI & Data Science curriculum. It runs **100% on a laptop**: Llama 3.2 3B in Ollama, BM25 search written in plain Python, and no cloud API.
Every answer shows its page and passage, and the assistant says "NOT IN DOCUMENT" when the answer isn't there.
On my 25-question test it scored **80% accuracy, hallucinated once (4%) and refused all 5 trick questions**. Switching from the 1B to the 3B model cut hallucinations from 28% to 4%.
I also scored 25 private universities for AI-enabled-campus fit using official NIRF 2025 data.

## Tools used, and where
| Tool | Used for |
|---|---|
| **Ollama + Llama 3.2 (1B and 3B)**, open weights | The local language model, which is the core of the assistant |
| **Python**: PyMuPDF, requests, psutil, xlsxwriter, reportlab | PDF reading, the local API calls, memory measurement, Excel sheets, PDF reports |
| **Claude (Anthropic), an AI assistant** | Helped write and debug the code, the evaluation script and the scoring rules, and drafted these documents. I reviewed, ran and tested everything and can explain every line (see `docs/Live_Call_Study_Guide.md`). |
| **NIRF 2025 official website** | Public data for the university scoring |
| **AICTE website** | The source PDF |

## Time spent
About 6 hours in total: building (2 h), writing the questions and running the evaluation, where both full runs take about 35 min of CPU time (2 h), university research and scoring (1 h), and documents and videos (1 h).

## What I would build in week one with you
1. **Day 1-2: fix the three failures** (per-course chunking, Roman-numeral fix, a less over-cautious prompt) and grow the test set to 100 questions, with a target of 90%+ accuracy and under 3% hallucination.
2. **Day 3: a "drop any PDF" version for Coding Pro.** A university uploads its own regulations, syllabus and placement handbook, and gets the same cited, offline assistant on its own server. This makes a ready demo for VC meetings.
3. **Day 4: AI exam question generator.** Generate MCQs and short questions from any syllabus unit with the source page attached, so faculty can check them in seconds. This feeds the AI exams part of the AI enabled campus.
4. **Day 5: speed and voice.** Benchmark smaller and faster models (e.g. Qwen 2.5 1.5B, Gemma 2 2B, Phi-3.5 mini) and test a voice question-and-answer flow in the spirit of Planto's on-device Vani agent. Then present a one-page report of the results.
