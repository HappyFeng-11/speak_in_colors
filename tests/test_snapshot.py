import unittest
from shapely.geometry import shape

from src.analysis import load_data


class SnapshotTests(unittest.TestCase):
    def test_coverage_and_identifiers(self):
        collection, frame = load_data()
        self.assertEqual(len(frame), 242)
        self.assertTrue(frame.index.is_unique)
        self.assertTrue(frame.geoid.str.fullmatch(r"06075\d{6}").all())
        self.assertEqual(collection["excluded_zero_population_geoids"], ["06075990100", "06075990200"])
        self.assertTrue(all(not shape(f["geometry"]).is_empty for f in collection["features"]))

    def test_estimates_and_denominators(self):
        _, frame = load_data()
        row = frame.loc["06075010101"]
        self.assertEqual((row.population, row.hispanic, row.foreign_born), (2004, 336, 946))
        for group in ["foreign_born", "hispanic"]:
            share = frame[group + "_pct"]
            self.assertTrue(share.dropna().between(0, 100).all())
            self.assertTrue(share[frame.population == 0].isna().all())
