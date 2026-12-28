"""Builds the two submission spreadsheets from the raw results:
   Evaluation_Sheet.xlsx        (all 25 questions, answers, scores, before/after table)
   University_Scoring_Sheet.xlsx
"""
import json, glob, os
import xlsxwriter

runs = [json.load(open(p, encoding="utf-8")) for p in sorted(glob.glob("eval/results/*.json"))]

wb = xlsxwriter.Workbook("Evaluation_Sheet.xlsx")
H = wb.add_format({"bold": True, "bg_color": "#0B1F3A", "font_color": "white", "text_wrap": True, "valign": "top", "border": 1})
T = wb.add_format({"text_wrap": True, "valign": "top", "border": 1})
G = wb.add_format({"text_wrap": True, "valign": "top", "border": 1, "bg_color": "#E5F5EA"})
R = wb.add_format({"text_wrap": True, "valign": "top", "border": 1, "bg_color": "#FDE7E7"})
Y = wb.add_format({"text_wrap": True, "valign": "top", "border": 1, "bg_color": "#FFF6DB"})
B = wb.add_format({"bold": True, "font_size": 14})

# --- summary / before-after
ws = wb.add_worksheet("Before vs After")
ws.write(0, 0, "CurriculumGPT - evaluation summary (25 questions, scored automatically by eval/run_eval.py)", B)
keys = ["model", "chunk_words", "top_k", "accuracy_overall_%", "accuracy_easy_%", "accuracy_hard_%", "accuracy_not_in_doc_%",
        "hallucinations", "hallucination_rate_%", "missed_refusals", "retrieval_hit_rate_%", "avg_response_s", "max_response_s",
        "peak_ollama_ram_mb", "peak_python_ram_mb", "machine"]
ws.write(2, 0, "Metric", H)
for j, r in enumerate(runs):
    ws.write(2, j + 1, r["summary"]["tag"], H)
for i, k in enumerate(keys):
    ws.write(3 + i, 0, k, T)
    for j, r in enumerate(runs):
        ws.write(3 + i, j + 1, r["summary"].get(k), T)
ws.set_column(0, 0, 26); ws.set_column(1, len(runs), 30)

# --- one sheet per run with every question
for r in runs:
    ws = wb.add_worksheet(r["summary"]["tag"][:31])
    cols = ["id", "level", "question", "expected_facts", "gold_pages", "answer", "pages_shown", "retrieval_hit", "verdict", "score", "seconds"]
    widths = [5, 10, 40, 26, 10, 55, 12, 9, 15, 6, 8]
    for j, c in enumerate(cols):
        ws.write(0, j, c, H); ws.set_column(j, j, widths[j])
    for i, row in enumerate(r["rows"], 1):
        fmt = G if row["verdict"] == "CORRECT" else R if row["verdict"] == "HALLUCINATION" else Y
        for j, c in enumerate(cols):
            v = row[c]
            ws.write(i, j, ", ".join(map(str, v)) if isinstance(v, list) else ("" if v is None else v), fmt if c == "verdict" else T)
    ws.freeze_panes(1, 0)

ws = wb.add_worksheet("Scoring rules")
for i, line in enumerate([
    "CORRECT: every required fact (expected_facts) is in the answer and the model did not refuse; for not-in-document questions, the model said NOT IN DOCUMENT.",
    "HALLUCINATION: the model gave an answer that is wrong, or invented an answer to a question the document cannot answer.",
    "MISSED: the model said NOT IN DOCUMENT although the answer is in the document (safe but unhelpful).",
    "retrieval_hit: at least one correct page was among the passages given to the model.",
    "Page numbers are PDF page numbers (as shown by a PDF viewer), which are 1 higher than the numbers printed in the page footer.",
    "Timing and memory measured on a CPU-only laptop; peak RAM is sampled every 0.5 s for the Ollama server and the Python process."]):
    ws.write(i, 0, line)
ws.set_column(0, 0, 160)
wb.close()

# --- universities
u = json.load(open("universities/university_scores.json", encoding="utf-8"))
wb = xlsxwriter.Workbook("University_Scoring_Sheet.xlsx")
H = wb.add_format({"bold": True, "bg_color": "#0B1F3A", "font_color": "white", "text_wrap": True, "valign": "top", "border": 1})
T = wb.add_format({"text_wrap": True, "valign": "top", "border": 1})
TOP = wb.add_format({"text_wrap": True, "valign": "top", "border": 1, "bg_color": "#E5F5EA", "bold": True})
ws = wb.add_worksheet("Scored list")
cols = [("fit_rank", "Fit rank"), ("fit_score", "Fit score /100"), ("name", "University"), ("city", "City"), ("state", "State"),
        ("nirf_rank", "NIRF 2025 Engg rank"), ("nirf_score", "NIRF score"), ("TLR", "TLR"), ("RPC", "RPC"), ("GO", "GO"),
        ("OI", "OI"), ("PERCEPTION", "Perception"), ("TLR_n", "TLR norm (20%)"), ("GO_gap_n", "Placement gap norm (25%)"),
        ("PERC_gap_n", "Brand gap norm (15%)"), ("nirf_score_n", "Credibility norm (20%)"), ("RPC_n", "Research norm (10%)"), ("OI_n", "Diversity norm (10%)")]
for j, (k, name) in enumerate(cols):
    ws.write(0, j, name, H)
for i, r in enumerate(u["rows"], 1):
    for j, (k, _) in enumerate(cols):
        v = r[k]
        ws.write(i, j, int(v) if k == "nirf_rank" else v, TOP if r["fit_rank"] <= 5 else T)
ws.set_column(0, 1, 8); ws.set_column(2, 2, 48); ws.set_column(3, 4, 14); ws.set_column(5, 17, 11)
ws.freeze_panes(1, 3)
ws.write(len(u["rows"]) + 2, 0, "Source: NIRF 2025 Engineering ranking, Ministry of Education - https://www.nirfindia.org/Rankings/2025/EngineeringRanking.html (accessed 28 Dec 2026). Selection rule: the 25 highest-ranked private / deemed private universities on that list.")
ws2 = wb.add_worksheet("Features explained")
ws2.write_row(0, 0, ["Feature", "Weight", "Why it matters for an AI enabled campus"], H)
for i, (k, why) in enumerate(u["why"].items(), 1):
    ws2.write_row(i, 0, [k, u["weights"][k], why], T)
ws2.set_column(0, 0, 14); ws2.set_column(1, 1, 8); ws2.set_column(2, 2, 120)
wb.close()
print("sheets written")
