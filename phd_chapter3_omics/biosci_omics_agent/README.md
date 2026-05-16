# Biosciences Omics Research Agent

Modular research-agent scaffold for Chapter 3 of a PhD thesis:

**Omics and Phenotypic Data Integration for Predictive Ecotoxicology and Chemical Risk Assessment**

Chapter 3 focus:

**Mapping Chemical-Induced Transcriptomic Responses Across Resolutions**

The first working milestone is metadata discovery and dataset inventory. The workflow searches public metadata sources, records traceable dataset candidates, ranks them for feasibility, and writes supervisor-ready reports. It does **not** download large FASTQ/BAM files.

## Quick Start

From this directory:

```powershell
python scripts/run_workflow.py --max-results 3
```

Main outputs:

- `data_inventory.csv`
- `top_10_datasets.csv`
- `grs3_open_dataset_candidates.csv`
- `dataset_shortlist.md`
- `reports/supervisor_update.md`
- `reports/weekly_supervisor_update.md`
- `chemical_ontology_mapped.csv`
- `evidence_audit.csv`
- `source_file_audit.csv`
- `figure_plan.csv`
- `thesis_linking_matrix.csv`
- `risk_and_limitations.csv`
- `data/inventory/repository_search_queries.csv`

Build the thesis-aligned dataset landscape from seed accessions:

```powershell
python scripts/build_grs3_dataset_landscape.py
```

The YAML config files are intentionally JSON-compatible, so the workflow can run even if `PyYAML` is not installed.

## Install Optional Dependencies

```powershell
python -m pip install -r requirements.txt
```

Core runtime needs:

- `pandas`
- `requests`

Optional packages such as `PyYAML`, `GEOparse`, and `biopython` are listed for later expansion.

## Running Discovery Only

```powershell
python scripts/search_public_datasets.py --max-results 5
```

## Download Policy

The workflow is metadata-first. It records candidate processed-data and raw-data links in `download_manifest.csv`, but large raw sequencing files are not downloaded automatically.

To inspect safe processed-data downloads:

```powershell
python scripts/download_processed_data.py --dry-run
```

To actually download small processed files, pass `--execute`. The script checks file size with `HEAD` where possible and skips files larger than the configured limit.

## What Is Implemented Now

- Modular Python agents with clear responsibilities.
- Live metadata search for GEO, SRA, and BioStudies/ArrayExpress where public APIs respond.
- Prepared official search URLs for Expression Atlas, Single Cell Expression Atlas, LINCS, CTD, and Daphnia-focused follow-up sources.
- Inventory schema with traceable `source_link` and `evidence_notes`.
- Daphnia-specific inventory and shortlist.
- Metadata curation heuristics.
- Chemical-name standardisation with synonym/category columns.
- Evidence audit for accession, source link, paper/publication link, and missing metadata.
- GEO supplementary-directory file audit that records candidate processed files without downloading them.
- Dataset ranking for Chapter 3 feasibility.
- Figure planning, thesis-linking, and risk/limitation reports.
- GRS3 thesis-plan config and open public dataset landscape generation.
- Weekly supervisor update plus Chapter 3 planning reports.
- Safe download manifest and placeholder raw-data script.
- Analysis templates for bulk, microarray, single-cell, spatial, pathway, and cross-species work.
- Smoke tests for schema and ranking logic.

## What Is Still a Template

- Full processed expression download and parsing.
- GEO supplemental-file selection beyond candidate FTP directories.
- DESeq2, edgeR, limma, Scanpy, and spatial workflows.
- Orthology retrieval and validation for Daphnia magna.
- AOP mapping, which is represented only as a structured interpretation section until real evidence is added.

## Notes on Evidence

Every row in `data_inventory.csv` should come from a real public metadata response. If an API is unavailable, the system writes prepared search URLs instead of fabricating accessions.
