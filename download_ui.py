#!/usr/bin/env python3
"""Download Perfetto UI static files from ui.perfetto.dev for offline/intranet use."""

import json
import os
import re
import sys
import urllib.request
from pathlib import Path

BASE_URL = "https://ui.perfetto.dev"
OUT_DIR = Path(__file__).parent / "perfetto-ui"

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    for i in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return resp.read()
        except Exception as e:
            if i == 2:
                raise
            print(f"  retry {url}: {e}")

def get_version():
    html = fetch(BASE_URL + "/").decode()
    m = re.search(r"data-perfetto_version='([^']+)'", html)
    if not m:
        raise RuntimeError("Cannot find version in HTML")
    vmap = json.loads(m.group(1).replace("&quot;", '"'))
    return vmap["stable"]

def download_file(rel_path, out_dir):
    url = f"{BASE_URL}/{rel_path}"
    out_path = out_dir / rel_path
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if out_path.exists():
        print(f"  skip {rel_path} (exists)")
        return
    data = fetch(url)
    out_path.write_bytes(data)
    size_kb = len(data) / 1024
    print(f"  {size_kb:7.1f} KB  {rel_path}")

def main():
    print("Fetching version info...")
    version = get_version()
    print(f"Stable version: {version}")
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Root files
    print("\n--- Root files ---")
    download_file("index.html", OUT_DIR)
    download_file("service_worker.js", OUT_DIR)
    download_file("service_worker.js.map", OUT_DIR)

    # 2. Versioned assets
    print(f"\n--- Versioned assets ({version}/) ---")
    assets = [
        f"{version}/frontend_bundle.js",
        f"{version}/frontend_bundle.js.map",
        f"{version}/frontend.css",
        f"{version}/engine_bundle.js",
        f"{version}/engine_bundle.js.map",
        f"{version}/trace_processor.wasm",
        f"{version}/assets/MaterialSymbolsOutlined.woff2",
        f"{version}/assets/Roboto.woff2",
        f"{version}/assets/RobotoMono.woff2",
    ]
    for a in assets:
        try:
            download_file(a, OUT_DIR)
        except Exception as e:
            print(f"  WARN: {a} - {e}")

    # 3. Try to discover additional chunk files by scanning frontend_bundle.js
    print(f"\n--- Dynamic chunks ---")
    bundle_path = OUT_DIR / f"{version}/frontend_bundle.js"
    if bundle_path.exists():
        content = bundle_path.read_text(errors="ignore")
        # Find dynamic import patterns like: import("./chunk-xxx.js")
        chunks = set(re.findall(r'"\./(chunk-[^"]+\.js)"', content))
        chunks.update(re.findall(r"'\./(chunk-[^']+\.js)'", content))
        for chunk in chunks:
            rel = f"{version}/{chunk}"
            try:
                download_file(rel, OUT_DIR)
            except Exception as e:
                print(f"  WARN: {rel} - {e}")

    print(f"\nDone! Files saved to: {OUT_DIR}")
    print(f"Total size: {sum(f.stat().st_size for f in OUT_DIR.rglob('*') if f.is_file()) / 1024 / 1024:.1f} MB")
    print(f"\nTo use: python3 -m http.server 8080 --directory {OUT_DIR}")

if __name__ == "__main__":
    main()
