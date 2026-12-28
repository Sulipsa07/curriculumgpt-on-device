"""Score 25 private universities for fit with an "AI enabled campus" (Coding Pro by Reducate.ai).

Data: NIRF 2025 Engineering ranking (official, nirfindia.org), the 25 highest-ranked private / deemed
private universities. All five NIRF parameter scores are public, out of 100.

Idea: the best buyer is a university that is STRONG enough to invest (scale, resources, credibility)
but still has a clear GAP that an AI enabled campus fixes (placements, brand). So we mix both.
"""
import csv, json

W = {   # feature: (weight, direction, why)
    "TLR":        (0.20, +1, "Teaching, Learning & Resources: student strength, faculty, labs. Bigger and better resourced = more licences and can host an AI Centre of Excellence."),
    "GO_gap":     (0.25, +1, "100 - Graduation Outcome (placements, median salary, higher studies). A bigger gap = more pain that AI mock interviews and job preparation solve. Highest weight: this is what a VC is judged on."),
    "PERC_gap":   (0.15, +1, "100 - Perception (how employers/academics rate them). A low score = strong reason to buy a visible 'AI enabled campus' brand story for admissions."),
    "nirf_score": (0.20, +1, "Overall NIRF score: credibility and budget. Filters out campuses that need it but cannot pay or implement."),
    "RPC":        (0.10, +1, "Research & Professional Practice: faculty who can co-run AI labs, projects and publications with us."),
    "OI":         (0.10, +1, "Outreach & Inclusivity: students from many states/backgrounds - AI tutoring and AI exams help a diverse batch most."),
}

rows = list(csv.DictReader(open("nirf2025_private.csv", encoding="utf-8")))
for r in rows:
    for k in ["nirf_score", "TLR", "RPC", "GO", "OI", "PERCEPTION"]:
        r[k] = float(r[k])
    r["GO_gap"] = 100 - r["GO"]
    r["PERC_gap"] = 100 - r["PERCEPTION"]

# min-max normalise every feature to 0..100 across the 25, then weight
for f in W:
    lo, hi = min(r[f] for r in rows), max(r[f] for r in rows)
    for r in rows:
        r[f + "_n"] = round(100 * (r[f] - lo) / (hi - lo), 1)
for r in rows:
    r["fit_score"] = round(sum(W[f][0] * r[f + "_n"] for f in W), 1)

rows.sort(key=lambda r: -r["fit_score"])
for i, r in enumerate(rows, 1):
    r["fit_rank"] = i
json.dump({"weights": {k: v[0] for k, v in W.items()}, "why": {k: v[2] for k, v in W.items()}, "rows": rows},
          open("university_scores.json", "w", encoding="utf-8"), indent=1)
for r in rows:
    print(f"{r['fit_rank']:>2}. {r['fit_score']:5.1f}  NIRF#{int(r['nirf_rank']):<3} {r['name'][:55]:55} TLR {r['TLR_n']:5.1f} GOgap {r['GO_gap_n']:5.1f} PERCgap {r['PERC_gap_n']:5.1f} NIRF {r['nirf_score_n']:5.1f}")
