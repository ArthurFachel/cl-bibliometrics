# Continual Learning Bibliometrics

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.23525601.svg)](https://doi.org/10.5281/zenodo.23525601)
[![Code: MIT](https://img.shields.io/badge/code-MIT-blue)](LICENSE)
[![Data: CC0](https://img.shields.io/badge/data-CC0-lightgrey)](https://openalex.org)

**Who moved continual learning to LLMs? An open dataset of 9,326 papers, and the code behind every number.**

![Continual learning papers per year, share using LLMs or PEFT, and share by China and the US](figures/overview.png)

[3-page report](docs/report.pdf) · [Download the data](https://github.com/ArthurFachel/cl-bibliometrics/releases/latest) · [Methods and full results](docs/methods.md) · [Cite](#cite)

## What the data shows

- **The field grew 2.8x in three years**, from 756 new papers in 2022 to 2,112 in 2025.
- **LLMs and pre-trained models took over the growth.** They appear in 2.5% of 2019 papers and 39% of 2026 papers.
- **China overtook the US in 2022** and now has an author on 53% of papers (2023-2026), against 18% for the US.
- **US and company labs wrote the early work others built on.** US papers were 35% of the 2018-2023 LLM/PEFT work but got 60% of its citations inside the field (95% CI 36-75%). For 2024-2025 papers, China gets 77%.
- **Benchmarks lag behind.** Only 14% of the 2026 papers that name or cite a benchmark use a language one. That is a lower bound, because the detector misses most of them.

Snapshot of 2026-10-19, so 2026 is a partial year. Details, tables and confidence intervals: [`docs/methods.md`](docs/methods.md).

## Use the data

Download `cl-bibliometrics-processed-2026-10-19.zip` from the [latest release](https://github.com/ArthurFachel/cl-bibliometrics/releases/latest) and unzip it at the repo root. No API key needed.

```python
import polars as pl

works = pl.read_parquet("data/processed/works.parquet")
tags = pl.read_parquet("data/processed/subareas.parquet").select("id", "peft_llm", "replay")

papers = works.filter(
    pl.col("in_scope") & pl.col("is_canonical") & pl.col("is_focused") & ~pl.col("repository_only")
).join(tags, on="id", how="left")
print(papers.height)  # 9326

# most cited replay papers that use LLMs or pre-trained models
print(papers.filter(pl.col("peft_llm") & pl.col("replay"))
      .sort("cited_by_count", descending=True)
      .select("first_year", "title", "cited_by_count", "doi").head(10))
```

| file | rows | one row per |
|---|---|---|
| `works.parquet` | 24,264 | paper: title, abstract, year, venue, citations, corpus flags |
| `subareas.parquet` | 9,879 | paper: replay, regularization, PEFT/LLM, RL, federated and other tags |
| `authorships.parquet` | 100,720 | author and affiliation of a paper, with country and institution type |
| `references.parquet` | 436,215 | citation from a paper to another work |

Only want the numbers? Every table is a CSV in [`results/`](results).

## Can you trust it?

- Every number comes from a dated OpenAlex snapshot, and the analyses can be re-run from the release data.
- The tagging rules were frozen before being scored on held-out papers. Only tags with F1 of at least 0.7 under all three LLM labellers are used.
- China's affiliations match the ones publishers deposit in Crossref, with precision and recall of 0.99.
- There is no human gold set: the scores measure agreement with LLM labellers. See [Limitations](#limitations).

## Reproduce

```bash
python3.11 -m venv .venv && .venv/bin/pip install -r requirements.txt
# with the release data unzipped at the repo root:
make growth subareas networks benchmarks drivers overview
make test
```

To rebuild the corpus from OpenAlex:

```bash
export OPENALEX_API_KEY=...   # free key, https://openalex.org/settings/api
make all
```

<details>
<summary>Code layout</summary>

```
src/clbib/
  config.py       corpus definition: queries, scope, focus rule, repository list, paths
  corpus.py       the analysis corpus filter, used by every analysis
  fetch.py        OpenAlex cursor pagination, resumable
  clean.py        parquet tables (works, authorships, references) and dedup
  growth.py       F1 tables and figure
  recall.py       recall check against 45 scout-confirmed papers
  subareas.py     F2 rule-based tags
  validate.py     sample drawing and rule scoring
  llm_label.py    LLM labellers and pairwise agreement
  networks.py     F3 countries, industry, institution and author networks
  benchmarks.py   F4 benchmark mentions and dataset citations
  drivers.py      F5 early adopters and citation influence of PEFT/LLM work
  country_validate.py    F3 check: OpenAlex countries vs Crossref affiliations
  benchmark_validate.py  F4 check: benchmark detector vs LLM labellers
  nlp_validate.py        F4 round 2: NLP & LLM detector on a fresh sample
  overview.py     the figure at the top of this README
  sensitivity.py  headline numbers with and without repository-only works
tests/            parsing, dedup, tag rules, benchmark regexes, network building
validation/       samples, label files and labelling guide
```

</details>

## Limitations

- Retrieval is keyword-based. Papers that never say "continual learning" or "catastrophic forgetting" (e.g. "model editing", "incremental learning" alone) are missed.
- Sub-area validation uses LLM labels only. Agreement across three labellers makes the tags more credible, but it isn't a human gold standard.
- OpenAlex fields, topics and institution data are machine-assigned. Affiliations are missing for 10-39% of works per year, more often on arXiv, and author disambiguation is OpenAlex's.
- Benchmarks are only visible when an abstract names them or a reference list exists; most papers show neither. Even when the abstract names one, the detector misses about three in four language datasets (round-2 recall 0.25).
- The country check covers only works with a non-arXiv DOI and Crossref affiliations, and only 30 works without an OpenAlex country.
- The repository rule is source-based. It can't catch low-quality work posted on arXiv, and it drops a legitimate paper that only exists on Zenodo.
- 2026 is a partial year.
- The citation analysis (F5) only covers works with an abstract in OpenAlex. That leaves out some influential papers, such as DualPrompt (ECCV 2022), because OpenAlex has no abstract for most of the Springer papers in the corpus.

## Cite

```bibtex
@software{fachel2026clbib,
  author    = {Fachel, Arthur},
  title     = {Continual Learning Bibliometrics: who moved continual learning to LLMs},
  year      = {2026},
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.23525601}
}
```

## Author

[Arthur Fachel](https://github.com/ArthurFachel), Data Science @ PUCRS, MALTA Lab. Found a mistake or a missing paper? [Open an issue](https://github.com/ArthurFachel/cl-bibliometrics/issues).

## License

Code: MIT. Data: OpenAlex metadata is CC0.
