#!/usr/bin/env python3
"""Confirm local PDFs and download openly available sources when absent."""
from pathlib import Path
import json, sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
ROOT=Path(__file__).resolve().parents[1]

def main() -> int:
    try: import requests
    except ImportError:
        print("Install requests with: pip install -r requirements.txt"); return 1
    headers={"User-Agent":"scientific-conflict-detection/0.1 (educational use)"}
    for source in sorted((ROOT/"data"/"inputs").glob("pair*.json")):
        record=json.loads(source.read_text())
        for key in ("paper_a","paper_b"):
            paper=record[key]; local=ROOT/paper["pdf_path"]
            if local.is_file():
                print(f"Present: {local.relative_to(ROOT)}"); continue
            url=paper["doi_or_url"]
            if "arxiv.org/abs/" in url: url=url.replace("/abs/","/pdf/")+".pdf"
            elif "aclanthology.org/" in url: url=url.rstrip("/")+".pdf"
            elif "jmlr.org/papers/" in url:
                stem=url.rstrip("/").split("/")[-1].removesuffix(".html")
                url=f"https://jmlr.org/papers/volume15/{stem}/{stem}.pdf"
            elif "openaccess.thecvf.com/" in url: url=url.replace(".html", ".pdf")
            try:
                response=requests.get(url,headers=headers,timeout=30); response.raise_for_status()
                if not response.content.startswith(b"%PDF"):
                    print(f"Not a PDF response for {paper['title']}: {url}"); continue
                local.parent.mkdir(parents=True,exist_ok=True); local.write_bytes(response.content)
                print(f"Downloaded: {local.relative_to(ROOT)}")
            except Exception as exc: print(f"Download unavailable for {paper['title']}: {exc}")
    return 0

if __name__=="__main__": raise SystemExit(main())
