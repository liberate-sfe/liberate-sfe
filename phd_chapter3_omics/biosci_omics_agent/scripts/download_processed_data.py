"""Safely download small processed files listed in download_manifest.csv.

Default mode is dry-run. Raw sequencing files are intentionally ignored.
"""

from __future__ import annotations

import argparse
import time
from pathlib import Path
from urllib.parse import urlparse

import pandas as pd
import requests


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--manifest",
        type=Path,
        default=PROJECT_ROOT / "download_manifest.csv",
        help="Path to download manifest.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=PROJECT_ROOT / "data" / "raw" / "processed_downloads",
        help="Directory for downloaded processed files.",
    )
    parser.add_argument(
        "--max-mb",
        type=float,
        default=50.0,
        help="Skip files larger than this size when Content-Length is available.",
    )
    parser.add_argument(
        "--execute",
        action="store_true",
        help="Actually download files. Without this flag, print actions only.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Explicit dry-run flag for readability.",
    )
    return parser.parse_args()


def is_probable_file_url(url: str) -> bool:
    path = urlparse(url).path
    return "." in Path(path).name and not path.endswith("/")


def safe_filename(accession: str, url: str) -> str:
    name = Path(urlparse(url).path).name
    if not name:
        name = f"{accession}_processed_download"
    return f"{accession}_{name}".replace("/", "_").replace("\\", "_")


def content_length_mb(session: requests.Session, url: str, timeout: int = 30) -> float | None:
    try:
        response = session.head(url, allow_redirects=True, timeout=timeout)
        if not response.ok:
            return None
        length = response.headers.get("Content-Length")
        return int(length) / (1024 * 1024) if length else None
    except requests.RequestException:
        return None


def download(session: requests.Session, url: str, output_path: Path, timeout: int = 60) -> None:
    with session.get(url, stream=True, timeout=timeout) as response:
        response.raise_for_status()
        with output_path.open("wb") as handle:
            for chunk in response.iter_content(chunk_size=1024 * 1024):
                if chunk:
                    handle.write(chunk)


def main() -> None:
    args = parse_args()
    if not args.manifest.exists():
        raise FileNotFoundError(f"Manifest not found: {args.manifest}")

    manifest = pd.read_csv(args.manifest).fillna("")
    session = requests.Session()
    args.output_dir.mkdir(parents=True, exist_ok=True)

    for _, row in manifest.iterrows():
        url = str(row.get("processed_candidate_url", "")).strip()
        accession = str(row.get("accession", "")).strip() or "unknown_accession"
        if not url:
            continue
        if not is_probable_file_url(url):
            print(f"[manual] {accession}: inspect directory/page {url}")
            continue
        size_mb = content_length_mb(session, url)
        if size_mb is not None and size_mb > args.max_mb:
            print(f"[skip] {accession}: {size_mb:.1f} MB exceeds limit for {url}")
            continue
        output_path = args.output_dir / safe_filename(accession, url)
        if not args.execute:
            size_text = f"{size_mb:.1f} MB" if size_mb is not None else "unknown size"
            print(f"[dry-run] would download {accession}: {url} ({size_text})")
            continue
        print(f"[download] {accession}: {url}")
        download(session, url, output_path)
        time.sleep(0.5)


if __name__ == "__main__":
    main()

