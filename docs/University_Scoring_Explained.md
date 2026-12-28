# Part C - Which private universities are the best fit for an AI enabled campus?

**Data:** the official **NIRF 2025 Engineering ranking** (Ministry of Education, nirfindia.org), only public data.
**Selection rule:** the **25 highest-ranked private / deemed private universities** on that list (government institutions such as IITs, NITs and IIITs, and state universities are excluded).
**Sheet:** `University_Scoring_Sheet.xlsx` (raw NIRF scores, normalised scores and final fit score). The code is in `universities/score_universities.py`, so anyone can re-run it.

## The idea
A university is a good buyer for Coding Pro's AI enabled campus (AI Centre of Excellence, AI exams, AI interviews, job preparation) when it is:
1. **strong enough to invest**: it has scale, labs, faculty and credibility; and
2. **still feeling a gap the product fixes**: weak placements or a weak brand.

The very top private universities (BITS, VIT) score high on the first test but low on the second. They already place well and have a strong brand, so they need us least.

## Features (every one is a published NIRF 2025 parameter, out of 100; each is normalised 0-100 across the 25)

| Feature | Weight | Why |
|---|---|---|
| **Placement gap** = 100 - GO (Graduation Outcome: placements, median salary, higher studies) | **25%** | Biggest weight. Placements are what a Vice Chancellor is judged on, and they're exactly what AI mock interviews and job preparation improve. |
| **TLR**: Teaching, Learning & Resources (student strength, faculty ratio, spending) | 20% | Large, well-resourced campuses mean more student licences, and they can host an AI Centre of Excellence. |
| **Credibility**: overall NIRF score | 20% | Rules out campuses that need help but cannot pay for or implement a campus-wide programme. |
| **Brand gap** = 100 - Perception | 15% | A low employer and peer perception score is a strong reason to buy a visible "AI enabled campus" story for admissions. |
| **RPC**: Research & Professional Practice | 10% | Faculty who can co-run AI labs, projects and publications with us. |
| **OI**: Outreach & Inclusivity | 10% | Students from many states and backgrounds gain the most from AI tutoring and practice. |

## Why the top five are at the top
1. **Saveetha Institute of Medical and Technical Sciences, Chennai (NIRF #45):** it has the **lowest Perception score of all 25 (1.07)** and the **2nd-lowest Graduation Outcome (40.58)**, yet strong resources (TLR 75.8) and research (RPC 61.6). This is a well-funded campus with the largest visible gap.
   *Honest caveat:* Saveetha is best known for health sciences, so the first meeting should check how big its engineering intake really is.
2. **SRM Institute of Science and Technology, Chennai (NIRF #14):** a very large, credible and research-strong campus (RPC 68.9, the 2nd highest), but its GO (65.4) and Perception (17.5) trail VIT and BITS. Big licence volume, and a clear reason to compete on AI.
3. **KIIT, Bhubaneswar (NIRF #36):** strong TLR (78.6) and the **highest Outreach & Inclusivity score (77.3)**, but GO is only 60.3 and Perception 10.8. It has a large, diverse intake that needs placement support.
4. **Siksha 'O' Anusandhan (SOA), Bhubaneswar (NIRF #22):** the **highest TLR of all 25 (85.3)**, so it can deploy fast at scale. Its Perception of 24.0 leaves room for an AI brand story.
5. **Chandigarh University, Mohali (NIRF #31):** high research (57.9) and inclusivity (74.3) scores, but a GO of only 59.2. It is known for aggressive admissions marketing, where "AI enabled campus" fits naturally.

Two of the top five are in Odisha (KIIT, SOA) and two in Chennai (SRM, Saveetha), so a field visit can cover two prospects in one trip.

## Limits (being honest)
- NIRF measures the whole engineering institution, not its AI programme specifically. The next step would be to add public data on whether each one already runs a B.Tech AI&DS programme, its CSE intake (from AICTE approval data) and its NAAC grade.
- The weights are my judgement. The script lets you change them in one line and re-rank instantly.
