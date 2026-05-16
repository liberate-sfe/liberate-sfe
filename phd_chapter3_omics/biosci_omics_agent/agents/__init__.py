"""Shared schema and helpers for the Biosciences omics agents."""

from __future__ import annotations

from pathlib import Path
from typing import Iterable

import pandas as pd


INVENTORY_COLUMNS: list[str] = [
    "dataset_id",
    "database",
    "accession",
    "species",
    "tissue_or_cell_type",
    "data_type",
    "chemical_or_stressor",
    "exposure_dose",
    "exposure_duration",
    "control_available",
    "sample_size",
    "platform",
    "raw_data_available",
    "processed_data_available",
    "phenotype_available",
    "spatial_information_available",
    "relevance_to_chapter3",
    "relevance_to_daphnia_transfer",
    "limitations",
    "source_link",
    "evidence_notes",
]


def ensure_inventory_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Return a copy with all required inventory columns in a stable order."""
    result = df.copy()
    for column in INVENTORY_COLUMNS:
        if column not in result.columns:
            result[column] = ""
    extra_columns = [column for column in result.columns if column not in INVENTORY_COLUMNS]
    return result[INVENTORY_COLUMNS + extra_columns]


def empty_inventory() -> pd.DataFrame:
    """Create an empty inventory DataFrame with the canonical schema."""
    return pd.DataFrame(columns=INVENTORY_COLUMNS)


def safe_write_csv(df: pd.DataFrame, paths: Iterable[Path]) -> None:
    """Write a DataFrame to one or more paths, creating parent directories."""
    for path in paths:
        path.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(path, index=False)


def yes_no_unknown(value: object) -> str:
    """Normalise a loose boolean-like value to Yes, No, or Unknown."""
    text = str(value or "").strip().lower()
    if text in {"yes", "true", "1", "available", "y"}:
        return "Yes"
    if text in {"no", "false", "0", "not available", "n"}:
        return "No"
    return "Unknown"

