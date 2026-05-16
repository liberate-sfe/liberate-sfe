"""Evidence audit agent for dataset traceability and missing metadata."""

from __future__ import annotations

import logging
import re
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import pandas as pd

from agents import safe_write_csv


class EvidenceAuditAgent:
    """Audit dataset rows for source links, accessions, papers, and missing metadata."""

    ACCESSION_PATTERN = re.compile(
        r"^(GSE|GDS|GPL|SRP|SRA|SRR|SRX|PRJNA|E-|S-)[A-Z0-9-]*\d+",
        re.IGNORECASE,
    )
    REQUIRED_METADATA = [
        "species",
        "data_type",
        "chemical_or_stressor",
        "exposure_dose",
        "exposure_duration",
        "control_available",
        "sample_size",
        "tissue_or_cell_type",
    ]

    def __init__(
        self,
        project_root: Path,
        config: dict[str, Any],
        logger: logging.Logger | None = None,
    ) -> None:
        self.project_root = project_root
        self.config = config
        self.logger = logger or logging.getLogger(__name__)

    def run(self, metadata_df: pd.DataFrame) -> pd.DataFrame:
        """Write row-level evidence audit outputs."""
        audit_df = pd.DataFrame([self.audit_record(row) for _, row in metadata_df.iterrows()])
        safe_write_csv(
            audit_df,
            [
                self.project_root / "evidence_audit.csv",
                self.project_root / "data" / "inventory" / "evidence_audit.csv",
            ],
        )
        self._write_report(audit_df)
        return audit_df

    def audit_record(self, row: pd.Series | dict[str, Any]) -> dict[str, Any]:
        """Return a testable audit result for one dataset row."""
        get = row.get
        accession = str(get("accession", "") or "").strip()
        source_link = str(get("source_link", "") or "").strip()
        evidence_notes = str(get("evidence_notes", "") or "").strip()
        paper_link = str(
            get("paper_link", "")
            or get("publication_link", "")
            or get("publication_candidate_link", "")
            or ""
        ).strip()

        missing_metadata = [
            field
            for field in self.REQUIRED_METADATA
            if self._is_missing(get(field, ""))
        ]
        issues: list[str] = []
        if not accession:
            issues.append("missing accession")
        elif not self.ACCESSION_PATTERN.match(accession):
            issues.append("accession pattern requires manual verification")
        if not self._valid_url(source_link):
            issues.append("missing or invalid source link")
        if not evidence_notes:
            issues.append("missing evidence notes")
        if not paper_link:
            issues.append("paper/publication link not recorded")
        if missing_metadata:
            issues.append("missing metadata: " + ", ".join(missing_metadata))

        return {
            "dataset_id": get("dataset_id", ""),
            "database": get("database", ""),
            "accession": accession,
            "source_link": source_link,
            "paper_link": paper_link,
            "has_valid_accession_pattern": "Yes" if accession and self.ACCESSION_PATTERN.match(accession) else "No",
            "has_source_link": "Yes" if self._valid_url(source_link) else "No",
            "has_paper_link": "Yes" if self._valid_url(paper_link) else "No",
            "missing_metadata_fields": "; ".join(missing_metadata),
            "audit_status": "Pass with caveats" if not issues else "Needs review",
            "audit_issues": "; ".join(issues),
        }

    def _is_missing(self, value: Any) -> bool:
        text = str(value or "").strip().lower()
        return (
            not text
            or text.startswith("unknown")
            or text.startswith("not curated")
            or text in {"nan", "none", "missing"}
        )

    def _valid_url(self, value: str) -> bool:
        parsed = urlparse(value)
        return parsed.scheme in {"http", "https", "ftp"} and bool(parsed.netloc)

    def _write_report(self, audit_df: pd.DataFrame) -> None:
        path = self.project_root / "reports" / "evidence_audit.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        lines = [
            "# Evidence Audit",
            "",
            "Checks source links, accession-like identifiers, paper links, and missing metadata. This is a metadata audit, not proof that every source page has been manually reviewed.",
            "",
        ]
        if audit_df.empty:
            lines.append("No dataset rows available for audit.")
        else:
            needs_review = audit_df[audit_df["audit_status"] == "Needs review"]
            lines.extend(
                [
                    f"- Rows audited: {len(audit_df)}",
                    f"- Rows needing review: {len(needs_review)}",
                    "",
                    "## Common Issues",
                    "",
                ]
            )
            issue_counts: dict[str, int] = {}
            for issues in audit_df["audit_issues"].fillna(""):
                for issue in [item.strip() for item in issues.split(";") if item.strip()]:
                    issue_counts[issue] = issue_counts.get(issue, 0) + 1
            if issue_counts:
                for issue, count in sorted(issue_counts.items(), key=lambda item: item[1], reverse=True):
                    lines.append(f"- {issue}: {count}")
            else:
                lines.append("- No audit issues found.")
        path.write_text("\n".join(lines), encoding="utf-8")
