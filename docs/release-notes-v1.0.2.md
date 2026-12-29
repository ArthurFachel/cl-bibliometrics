Corrects the citation analysis (F5). The conclusions hold, but the published numbers change.

What was wrong
- src/clbib/drivers.py dropped works without an abstract in OpenAlex. That hid DualPrompt (Google, ECCV 2022), the second most cited PEFT/LLM work in the corpus, and 42% of the citations to 2018-2025 works counted now. The claim that L2P and CODA-Prompt are the two most cited PEFT/LLM works was wrong: they are first and third.

What changed (share of in-corpus citations, v1.0.1 -> v1.0.2)
- US, works of 2018-2023: 60% -> 66%.
- Company author, works of 2018-2023: 58% -> 65%.
- China, works of 2024-2025: 77% -> 77%.
- Citations to US works, by citing year: 67% -> 71% in 2023, 35% -> 37% in 2026.

Files affected: results/drivers_influence.csv, drivers_citing_year.csv, drivers_early_institutions.csv, drivers_top_cited.csv (new has_abstract column), figures/drivers.png, report.pdf. All other results are identical to v1.0.1.

Also new
- Shorter README with an overview figure and a data example. The full results moved to docs/methods.md.

Assets
- report.pdf: 3-page summary, updated.
- cl-bibliometrics-processed-2026-10-19.zip: same file as in v1.0.0 (sha256 05d7d5ba006f406f50fe801d74fc11ef183e62b9c68bdf09ddd8731884feda1c).
