import unittest

from clbib import overview


class OverviewTest(unittest.TestCase):
    def test_one_complete_row_per_year(self):
        d = overview.load()
        self.assertEqual(d["first_year"].to_list(), list(range(2018, 2027)))
        self.assertEqual(sum(d.null_count().row(0)), 0)

    def test_only_the_last_year_is_partial(self):
        partial = overview.load()["partial_year"].to_list()
        self.assertEqual(partial, [False] * 8 + [True])


if __name__ == "__main__":
    unittest.main()
