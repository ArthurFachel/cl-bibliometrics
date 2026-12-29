import unittest

import polars as pl

from clbib.drivers import adopters, citation_edges, cites_per_work, member, prepare, share


class TestDrivers(unittest.TestCase):
    def test_edges_merge_dedup_clusters(self):
        # W2 is the arXiv twin of canonical W1; citing either must count once for W1.
        raw = pl.DataFrame({"id": ["W1", "W2", "W3", "W4"], "cluster_id": [1, 1, 3, 4],
                            "is_canonical": [True, False, True, True]})
        refs = pl.DataFrame({"work_id": ["W3", "W3", "W4", "W1"],
                             "ref_id": ["W1", "W2", "W2", "W2"]})   # W1 -> W2 is a self-citation
        works = pl.DataFrame({"id": ["W1", "W3", "W4"], "first_year": [2022, 2024, 2025],
                              "peft_llm": [True, False, True]})
        e = citation_edges(raw, refs, works).sort("citing")
        self.assertEqual(e.select("citing", "cited").rows(), [("W3", "W1"), ("W4", "W1")])
        self.assertEqual(e["p_cited"].to_list(), [True, True])

    def test_share_whole_counting(self):
        d = pl.DataFrame({"countries": [["CN", "US"], ["CN"], ["US"]], "has_company": [False, True, False],
                          "cites": [2, 6, 2]})
        self.assertAlmostEqual(share(d, "CN", "cites"), 0.8)
        self.assertAlmostEqual(share(d, "US", "cites"), 0.4)    # CN-US work counts for both
        self.assertAlmostEqual(share(d, "company", "cites"), 0.6)
        self.assertEqual(d.select(member("company").sum()).item(), 1)

    def test_works_without_abstract_can_be_cited(self):
        # DualPrompt has no abstract in OpenAlex but its title carries the tag.
        raw = pl.DataFrame({"id": ["W1", "W2"], "first_year": [2022, 2024], "title": ["DualPrompt", "Other"],
                            "doi": ["a", "b"], "cited_by_count": [500, 0], "cluster_id": [1, 2],
                            "is_canonical": [True, True]})
        tags = pl.DataFrame({"id": ["W1", "W2"], "peft_llm": [True, False], "has_abstract": [False, True]})
        auth = pl.DataFrame({"work_id": ["W1", "W2"], "country": ["US", "CN"], "institution_id": ["I1", "I2"],
                             "institution_type": ["company", "education"]})
        works = prepare(raw, tags, auth)
        self.assertEqual(works.height, 2)
        edges = citation_edges(raw, pl.DataFrame({"work_id": ["W2"], "ref_id": ["W1"]}), works)
        self.assertEqual(cites_per_work(works, edges).select("id", "cites").rows(), [("W1", 1)])

    def test_adopters_compare_only_works_with_abstract(self):
        d = pl.DataFrame({"cohort": ["early"] * 3 + ["wave"] * 2, "has_country": [True] * 5,
                          "has_abstract": [True, True, False, True, True], "peft_llm": [True, False, True, True, False],
                          "countries": [["US"]] * 5, "has_company": [False] * 5})
        early = adopters(d).filter(pl.col("cohort") == "early")
        self.assertEqual(early["n_peft_llm"].unique().to_list(), [1])


if __name__ == "__main__":
    unittest.main()
