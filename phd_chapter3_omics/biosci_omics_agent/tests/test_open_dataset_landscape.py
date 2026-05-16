"""Tests for the GRS3 open dataset landscape agent."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from agents.open_dataset_landscape_agent import OpenDatasetLandscapeAgent  # noqa: E402


class OpenDatasetLandscapeAgentTests(unittest.TestCase):
    def setUp(self) -> None:
        self.agent = OpenDatasetLandscapeAgent(
            PROJECT_ROOT,
            {},
            {"thesis_title": "Test thesis", "student": "Test student"},
            {},
        )

    def test_geo_supplementary_url(self) -> None:
        url = self.agent.geo_supplementary_url("GSE269991")
        self.assertEqual(
            url,
            "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE269nnn/GSE269991/suppl/",
        )

    def test_score_prioritises_daphnia_processed_candidate(self) -> None:
        score = self.agent.score_landscape_row(
            {
                "thesis_relevance": "Chapter 3 and Chapter 5",
                "species": "Daphnia magna",
                "verification_status": "Verified by NCBI GEO E-utilities",
                "processed_data_available": "Yes",
                "control_available": "Yes",
                "sample_size": "12",
            }
        )
        self.assertGreaterEqual(score, 10)

    def test_recommended_use_for_daphnia_processed_candidate(self) -> None:
        use = self.agent.recommended_use(
            {
                "species": "Daphnia magna",
                "processed_data_available": "Yes",
            }
        )
        self.assertIn("High-priority Daphnia", use)


if __name__ == "__main__":
    unittest.main()

