#!/usr/bin/env bash
set -euo pipefail

echo "Raw FASTQ/BAM downloads are intentionally disabled."
echo "Review download_manifest.csv, confirm dataset size and terms, then write explicit commands."
echo "Example only, do not run blindly:"
echo "  fasterq-dump SRR_ACCESSION --split-files --outdir data/raw/SRR_ACCESSION"

