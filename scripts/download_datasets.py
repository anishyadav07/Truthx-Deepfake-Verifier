"""
Simple dataset manifest reader and downloader.
Usage:
  python scripts/download_datasets.py --manifest ../data/datasets.yml

Notes:
- Some datasets require manual steps (Kaggle, site agreements). The script will print instructions for those.
- Direct HTTP urls will be downloaded with streaming to avoid memory issues.
"""
import os
import sys
import argparse
import yaml
import requests
from urllib.parse import urlparse


def ensure_dir(path):
    os.makedirs(path, exist_ok=True)


def download_file(url, out_path):
    print(f"Downloading {url} -> {out_path}")
    resp = requests.get(url, stream=True)
    resp.raise_for_status()
    with open(out_path, "wb") as f:
        for chunk in resp.iter_content(chunk_size=8192):
            if chunk:
                f.write(chunk)
    print("Done")


def handle_entry(entry):
    name = entry.get('name')
    download = entry.get('download')
    local_dir = entry.get('local_dir', f"data/{name.lower().replace(' ','_')}")
    ensure_dir(local_dir)

    print('\n---')
    print(f"Dataset: {name}")
    print(f"Notes: {entry.get('notes','-')}")

    if not download or download in ('manual','kaggle'):
        if download == 'kaggle':
            print("Requires Kaggle CLI access. Example command:")
            print(f"  kaggle competitions download -c deepfake-detection-challenge -p {local_dir}")
        else:
            print("Manual download required. See 'source' for instructions.")
        return

    # handle comma-separated URLs
    urls = [u.strip() for u in download.split(',')]
    for url in urls:
        if url.startswith('http'):
            parsed = urlparse(url)
            filename = os.path.basename(parsed.path) or 'download.bin'
            out_path = os.path.join(local_dir, filename)
            try:
                download_file(url, out_path)
            except Exception as e:
                print(f"Failed to download {url}: {e}")
        elif url.startswith('git+repo:'):
            repo = url.split(':',1)[1]
            print(f"Clone the repo {repo} into {local_dir} (manual step):")
            print(f"  git clone {repo} {local_dir}")
        else:
            print(f"Unknown download type for {url}; please download manually.")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--manifest', default='data/datasets.yml')
    args = parser.parse_args()

    if not os.path.exists(args.manifest):
        print(f"Manifest not found: {args.manifest}")
        sys.exit(1)

    with open(args.manifest, 'r') as f:
        manifest = yaml.safe_load(f)

    for entry in manifest.get('datasets', []):
        handle_entry(entry)


if __name__ == '__main__':
    main()
