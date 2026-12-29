import unittest

import pandas as pd

from urban_heat_utils import (
    calculate_vulnerability,
    classify_heat,
    classify_risk,
    encode_time,
    nearest_indices,
)


class UrbanHeatUtilsTest(unittest.TestCase):
    def test_time_encoding(self):
        self.assertEqual(encode_time("Morning (9-12)"), 1)
        self.assertEqual(encode_time("Afternoon (12-3)"), 2)
        self.assertEqual(encode_time("Evening (3-6)"), 3)

    def test_heat_classification(self):
        self.assertEqual(classify_heat(46), "High")
        self.assertEqual(classify_heat(42), "Medium")
        self.assertEqual(classify_heat(35), "Low")

    def test_vulnerability_is_bounded(self):
        value = calculate_vulnerability(60, -1, 1)
        self.assertGreaterEqual(value, 0.0)
        self.assertLessEqual(value, 1.0)

    def test_risk_boundaries(self):
        self.assertEqual(classify_risk(0.71), "High Risk")
        self.assertEqual(classify_risk(0.41), "Moderate Risk")
        self.assertEqual(classify_risk(0.40), "Low Risk")

    def test_nearest_indices_filters_by_year_and_time(self):
        data = pd.DataFrame(
            {
                "Latitude_x": [12.8, 12.9, 12.9],
                "Longitude_x": [79.7, 79.7, 79.7],
                "NDVI": [0.3, 0.4, 0.5],
                "NDBI": [0.1, 0.2, 0.3],
                "Year": [2023, 2023, 2022],
                "Time": [1, 2, 1],
            }
        )
        ndvi, ndbi = nearest_indices(data, 12.85, 79.7, 2023, "Afternoon (12-3)")
        self.assertEqual((ndvi, ndbi), (0.4, 0.2))


if __name__ == "__main__":
    unittest.main()
