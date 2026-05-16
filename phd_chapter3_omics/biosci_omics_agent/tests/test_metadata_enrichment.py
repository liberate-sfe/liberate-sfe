"""Tests for metadata enrichment and safe source-file auditing."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from agents.data_access_agent import DataAccessAgent  # noqa: E402
from agents.dataset_discovery_agent import DatasetDiscoveryAgent  # noqa: E402


class MetadataExtractionTests(unittest.TestCase):
    def setUp(self) -> None:
        self.agent = DatasetDiscoveryAgent(
            PROJECT_ROOT,
            {"discovery": {"sources": {}}, "request_timeout_seconds": 5},
            {"core_terms": []},
            {"live_sources": {}, "prepared_search_sources": []},
        )

    def test_extract_duration_and_dose_from_summary_text(self) -> None:
        text = (
            "Daphnia magna were exposed for 24 h to a dilution series "
            "ranging from 66.7 to 0.021 uM."
        )
        self.assertEqual(self.agent._extract_exposure_duration(text), "24 h")
        self.assertEqual(self.agent._extract_exposure_dose(text), "66.7 to 0.021 uM")

    def test_publication_extraction_from_pubmed_and_doi(self) -> None:
        result = self.agent._extract_publication(
            {"pubmedids": ["12345678"]},
            "Example DOI 10.1000/example.dataset",
        )
        self.assertEqual(result["pmid"], "12345678")
        self.assertEqual(result["paper_link"], "https://pubmed.ncbi.nlm.nih.gov/12345678/")


class SourceFileAuditTests(unittest.TestCase):
    def test_classify_file_names(self) -> None:
        agent = DataAccessAgent(PROJECT_ROOT, {})
        classified = agent.classify_file_names(
            [
                "GSE123_counts_matrix.txt.gz",
                "GSE123_normalized_expression.csv.gz",
                "SRR123.fastq.gz",
                "GSE123_RAW.tar",
                "filelist.txt",
                "README.pdf",
            ]
        )
        self.assertEqual(len(classified["processed_files"]), 2)
        self.assertEqual(len(classified["raw_files"]), 2)
        self.assertEqual(len(classified["other_files"]), 2)

    def test_annotate_inventory_sets_processed_available(self) -> None:
        agent = DataAccessAgent(PROJECT_ROOT, {})
        inventory = pd.DataFrame(
            [
                {
                    "dataset_id": "TEST-1",
                    "accession": "GSE123",
                    "processed_data_available": "Unknown",
                    "raw_data_available": "Unknown",
                }
            ]
        )
        manifest = pd.DataFrame(
            [
                {
                    "dataset_id": "TEST-1",
                    "processed_file_count": 2,
                    "raw_file_count": 0,
                    "processed_file_names": "counts.txt.gz; metadata.csv",
                    "processed_data_available_evidence": "Found processed files",
                    "source_file_audit_status": "Audited",
                }
            ]
        )
        annotated = agent.annotate_inventory(inventory, manifest)
        self.assertEqual(annotated.loc[0, "processed_data_available"], "Yes")
        self.assertEqual(annotated.loc[0, "processed_file_count"], 2)


if __name__ == "__main__":
    unittest.main()
