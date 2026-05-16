"""Prepare safe data-access manifests without large automatic downloads."""

from __future__ import annotations

import html
import logging
import re
import time
from pathlib import Path
from typing import Any
from urllib.parse import urljoin

import pandas as pd
import requests

from agents import safe_write_csv


class DataAccessAgent:
    """Create download manifests and record safe access routes."""

    def __init__(
        self,
        project_root: Path,
        config: dict[str, Any],
        logger: logging.Logger | None = None,
    ) -> None:
        self.project_root = project_root
        self.config = config
        self.logger = logger or logging.getLogger(__name__)
        self.timeout = int(config.get("request_timeout_seconds", 30))
        audit_config = config.get("source_file_audit", {})
        self.source_file_audit_enabled = bool(audit_config.get("enabled", True))
        self.max_audit_datasets = int(audit_config.get("max_datasets_per_run", 25))
        self.max_files_per_dataset = int(audit_config.get("max_files_per_dataset", 30))
        self.audit_rate_limit_seconds = float(audit_config.get("rate_limit_seconds", 0.25))
        self.session = requests.Session()
        self.annotated_inventory: pd.DataFrame | None = None

    def run(self, inventory_df: pd.DataFrame) -> pd.DataFrame:
        """Build a manifest; do not download large files."""
        manifest_rows: list[dict[str, Any]] = []
        audit_rows: list[dict[str, Any]] = []
        for index, (_, row) in enumerate(inventory_df.iterrows()):
            manifest_row = self._manifest_row(row)
            if self.source_file_audit_enabled and index < self.max_audit_datasets:
                audit_row = self.audit_source_files(row, manifest_row.get("processed_candidate_url", ""))
                manifest_row.update(
                    {
                        "source_file_audit_status": audit_row["source_file_audit_status"],
                        "processed_file_count": audit_row["processed_file_count"],
                        "processed_file_names": audit_row["processed_file_names"],
                        "raw_file_count": audit_row["raw_file_count"],
                        "raw_file_names": audit_row["raw_file_names"],
                        "small_processed_file_urls": audit_row["small_processed_file_urls"],
                        "processed_data_available_evidence": audit_row[
                            "processed_data_available_evidence"
                        ],
                    }
                )
                audit_rows.append(audit_row)
                time.sleep(self.audit_rate_limit_seconds)
            else:
                manifest_row.update(self._empty_audit_fields("Not audited in this run"))
            manifest_rows.append(manifest_row)

        manifest_df = pd.DataFrame(manifest_rows)
        source_file_audit_df = pd.DataFrame(audit_rows)
        safe_write_csv(
            manifest_df,
            [
                self.project_root / "download_manifest.csv",
                self.project_root / "data" / "inventory" / "download_manifest.csv",
            ],
        )
        safe_write_csv(
            source_file_audit_df,
            [
                self.project_root / "source_file_audit.csv",
                self.project_root / "data" / "inventory" / "source_file_audit.csv",
            ],
        )
        self.annotated_inventory = self.annotate_inventory(inventory_df, manifest_df)
        safe_write_csv(
            self.annotated_inventory,
            [
                self.project_root / "data_inventory.csv",
                self.project_root / "data" / "inventory" / "data_inventory.csv",
                self.project_root / "data" / "inventory" / "data_inventory_access_checked.csv",
            ],
        )
        self._write_source_file_report(source_file_audit_df)
        return manifest_df

    def _manifest_row(self, row: pd.Series) -> dict[str, Any]:
        database = str(row.get("database", ""))
        accession = str(row.get("accession", ""))
        processed_link = ""
        raw_link = ""
        preferred = "metadata review first"
        notes = "Confirm file list and size from source before downloading."

        if database == "GEO" and accession.upper().startswith("GSE"):
            processed_link = self._geo_supplementary_url(accession)
            raw_link = f"https://www.ncbi.nlm.nih.gov/sra?term={accession}"
            preferred = "processed GEO supplementary files if expression matrix exists"
            notes = "Candidate GEO supplementary directory; script uses size checks before download."
        elif database == "SRA":
            raw_link = str(row.get("source_link", ""))
            preferred = "look for linked GEO/BioProject processed files before raw SRA"
            notes = "Raw sequencing files may be large; do not download without explicit approval."
        elif "BioStudies" in database:
            processed_link = str(row.get("source_link", ""))
            preferred = "BioStudies/ArrayExpress processed assay files where available"

        return {
            "dataset_id": row.get("dataset_id", ""),
            "database": database,
            "accession": accession,
            "preferred_data_route": preferred,
            "processed_candidate_url": processed_link,
            "raw_candidate_url": raw_link,
            "processed_download_allowed_by_default": "Yes",
            "raw_download_allowed_by_default": "No",
            "large_download_approval_required": "Yes",
            "download_status": "Not downloaded",
            "notes": notes,
        }

    def audit_source_files(self, row: pd.Series | dict[str, Any], url: str) -> dict[str, Any]:
        """Return a testable file-list audit for a source directory or page."""
        base = {
            "dataset_id": row.get("dataset_id", ""),
            "database": row.get("database", ""),
            "accession": row.get("accession", ""),
            "source_file_url": url,
        }
        if not url:
            return base | self._empty_audit_fields("No source file URL available")
        if not self._is_directory_url(url):
            return base | self._empty_audit_fields("Source URL is a page or file, not a listable directory")

        try:
            response = self.session.get(url, timeout=self.timeout)
            if response.status_code == 404:
                return base | self._empty_audit_fields("Directory not found")
            response.raise_for_status()
        except requests.RequestException as exc:
            self.logger.warning("Source file audit failed for %s: %s", url, exc)
            return base | self._empty_audit_fields(f"Request failed: {exc}")

        file_names = self.extract_file_names(response.text)
        classified = self.classify_file_names(file_names)
        processed_urls = [
            urljoin(url, name)
            for name in classified["processed_files"][: self.max_files_per_dataset]
        ]
        evidence = (
            f"Found {len(classified['processed_files'])} processed-like supplementary files"
            if classified["processed_files"]
            else "No processed-like supplementary files detected from directory listing"
        )
        return base | {
            "source_file_audit_status": "Audited",
            "processed_file_count": len(classified["processed_files"]),
            "processed_file_names": "; ".join(classified["processed_files"][: self.max_files_per_dataset]),
            "raw_file_count": len(classified["raw_files"]),
            "raw_file_names": "; ".join(classified["raw_files"][: self.max_files_per_dataset]),
            "other_file_count": len(classified["other_files"]),
            "other_file_names": "; ".join(classified["other_files"][: self.max_files_per_dataset]),
            "small_processed_file_urls": "; ".join(processed_urls),
            "processed_data_available_evidence": evidence,
        }

    def extract_file_names(self, directory_html: str) -> list[str]:
        """Extract file names from an Apache-style directory listing."""
        hrefs = re.findall(r'href=["\']([^"\']+)["\']', directory_html, flags=re.I)
        file_names = []
        for href in hrefs:
            decoded = html.unescape(href)
            lowered = decoded.lower()
            if (
                decoded.startswith("/")
                or decoded.startswith("?")
                or decoded.endswith("/")
                or lowered.startswith("http://")
                or lowered.startswith("https://")
                or lowered.startswith("mailto:")
            ):
                continue
            if decoded.lower() in {"parent directory", "../"}:
                continue
            file_names.append(decoded)
        return list(dict.fromkeys(file_names))

    def classify_file_names(self, file_names: list[str]) -> dict[str, list[str]]:
        """Classify source files without downloading them."""
        processed_patterns = [
            "count",
            "counts",
            "matrix",
            "expression",
            "normalized",
            "normalised",
            "rpkm",
            "fpkm",
            "tpm",
            "csv",
            "tsv",
            "txt",
            "xlsx",
            "xls",
        ]
        raw_patterns = ["fastq", "fq", "bam", "sam", "sra", "cram"]
        processed_files: list[str] = []
        raw_files: list[str] = []
        other_files: list[str] = []
        for name in file_names:
            lowered = name.lower()
            if any(token in lowered for token in ["filelist", "readme", "license"]):
                other_files.append(name)
            elif (
                any(pattern in lowered for pattern in raw_patterns)
                or "_raw" in lowered
                or lowered.startswith("raw")
                or lowered.endswith(".tar")
                or ".tar." in lowered
            ):
                raw_files.append(name)
            elif any(pattern in lowered for pattern in processed_patterns):
                processed_files.append(name)
            else:
                other_files.append(name)
        return {
            "processed_files": processed_files,
            "raw_files": raw_files,
            "other_files": other_files,
        }

    def annotate_inventory(
        self,
        inventory_df: pd.DataFrame,
        manifest_df: pd.DataFrame,
    ) -> pd.DataFrame:
        """Propagate file-audit evidence back to the dataset inventory."""
        if inventory_df.empty or manifest_df.empty or "dataset_id" not in manifest_df.columns:
            return inventory_df.copy()
        manifest_by_id = manifest_df.set_index("dataset_id").to_dict(orient="index")
        annotated = inventory_df.copy()
        for index, row in annotated.iterrows():
            manifest_row = manifest_by_id.get(row.get("dataset_id", ""), {})
            processed_count = int(manifest_row.get("processed_file_count", 0) or 0)
            raw_count = int(manifest_row.get("raw_file_count", 0) or 0)
            if processed_count > 0:
                annotated.at[index, "processed_data_available"] = "Yes"
            if raw_count > 0:
                annotated.at[index, "raw_data_available"] = "Yes"
            annotated.at[index, "processed_file_count"] = processed_count
            annotated.at[index, "processed_file_names"] = manifest_row.get(
                "processed_file_names", ""
            )
            annotated.at[index, "processed_data_evidence"] = manifest_row.get(
                "processed_data_available_evidence", ""
            )
            annotated.at[index, "source_file_audit_status"] = manifest_row.get(
                "source_file_audit_status", ""
            )
        return annotated

    def _is_directory_url(self, url: str) -> bool:
        return url.endswith("/")

    def _empty_audit_fields(self, status: str) -> dict[str, Any]:
        return {
            "source_file_audit_status": status,
            "processed_file_count": 0,
            "processed_file_names": "",
            "raw_file_count": 0,
            "raw_file_names": "",
            "other_file_count": 0,
            "other_file_names": "",
            "small_processed_file_urls": "",
            "processed_data_available_evidence": status,
        }

    def _write_source_file_report(self, audit_df: pd.DataFrame) -> None:
        path = self.project_root / "reports" / "source_file_audit.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        lines = [
            "# Source File Audit",
            "",
            "This audit lists candidate files from public source directories. It does not download expression data.",
            "",
        ]
        if audit_df.empty:
            lines.append("No source file directories were audited in this run.")
        else:
            audited = audit_df[audit_df["source_file_audit_status"] == "Audited"]
            lines.extend(
                [
                    f"- Rows audited: {len(audited)}",
                    f"- Rows with processed-like files: {int((audit_df['processed_file_count'] > 0).sum())}",
                    "",
                    "## Processed File Candidates",
                    "",
                ]
            )
            for _, row in audit_df[audit_df["processed_file_count"] > 0].head(15).iterrows():
                lines.append(
                    f"- {row.get('accession', '')}: {row.get('processed_file_count', 0)} files; "
                    f"{row.get('processed_file_names', '')}"
                )
        path.write_text("\n".join(lines), encoding="utf-8")

    def _geo_supplementary_url(self, accession: str) -> str:
        match = re.match(r"^(GSE)(\d+)$", accession.upper())
        if not match:
            return ""
        digits = match.group(2)
        prefix = f"GSE{digits[:-3]}nnn" if len(digits) > 3 else "GSEnnn"
        return f"https://ftp.ncbi.nlm.nih.gov/geo/series/{prefix}/{accession.upper()}/suppl/"
