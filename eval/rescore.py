"""Re-score saved answers with the current questions.json (no model call). Timing and memory are kept as measured."""
import glob, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from run_eval import has

qs = {q["id"]: q for q in json.load(open(os.path.join(HERE, "questions.json"), encoding="utf-8"))}
for path in glob.glob(os.path.join(HERE, "results", "*.json")):
    d = json.load(open(path, encoding="utf-8"))
    for r in d["rows"]:
        q = qs[r["id"]]
        r["gold_pages"] = q["pages"]
        r["expected_facts"] = " AND ".join("/".join(m) for m in q["must"]) or "NOT IN DOCUMENT"
        refused = r["verdict"] == "MISSED" or (q["level"] == "not_in_doc" and r["verdict"] == "CORRECT")
        if q["level"] == "not_in_doc":
            continue
        r["retrieval_hit"] = any(p in q["pages"] for p in r["pages_shown"])
        if not refused:
            r["verdict"] = "CORRECT" if all(has(r["answer"], a) for a in q["must"]) else "HALLUCINATION"
        r["score"] = int(r["verdict"] == "CORRECT")
    rows, s = d["rows"], d["summary"]
    acc = lambda lv=None: round(100 * sum(x["score"] for x in rows if lv in (None, x["level"])) / sum(1 for x in rows if lv in (None, x["level"])), 1)
    ans = [x for x in rows if x["level"] != "not_in_doc"]
    s.update({"accuracy_overall_%": acc(), "accuracy_easy_%": acc("easy"), "accuracy_hard_%": acc("hard"),
              "accuracy_not_in_doc_%": acc("not_in_doc"),
              "hallucinations": sum(x["verdict"] == "HALLUCINATION" for x in rows),
              "hallucination_rate_%": round(100 * sum(x["verdict"] == "HALLUCINATION" for x in rows) / len(rows), 1),
              "missed_refusals": sum(x["verdict"] == "MISSED" for x in rows),
              "retrieval_hit_rate_%": round(100 * sum(bool(x["retrieval_hit"]) for x in ans) / len(ans), 1)})
    json.dump(d, open(path, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(s["tag"], {k: s[k] for k in ["accuracy_overall_%", "accuracy_easy_%", "accuracy_hard_%", "accuracy_not_in_doc_%", "hallucinations", "missed_refusals", "retrieval_hit_rate_%", "avg_response_s", "peak_ollama_ram_mb"]})
