#!/usr/bin/env python3
"""
Fetch read-only content (pages + tables) from a Coda doc.
Usage: python3 fetch_coda.py --doc-url "https://coda.io/d/DocTitle_dXXXXXX"
Requires: CODA_API_TOKEN environment variable
"""

import argparse
import os
import re
import sys
import time
import urllib.error
import urllib.request
import json


BASE_URL = "https://coda.io/apis/v1"
_DOC_ID_RE = re.compile(r"_d_?([a-zA-Z0-9-]+)")


def _token() -> str:
    token = os.environ.get("CODA_API_TOKEN", "").strip()
    if not token:
        sys.exit("Error: CODA_API_TOKEN environment variable is not set.\nRun: export CODA_API_TOKEN=your_token_here")
    return token


def _get(path: str, params: dict = None) -> dict:
    url = f"{BASE_URL}{path}"
    if params:
        query = "&".join(f"{k}={v}" for k, v in params.items())
        url = f"{url}?{query}"
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {_token()}"})
    for attempt in range(5):
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.loads(resp.read())
        except urllib.error.HTTPError as e:
            if e.code == 429:
                time.sleep(2 ** attempt)
                continue
            body = e.read().decode(errors="replace")
            sys.exit(f"API error {e.code} on {url}:\n{body}")
        except urllib.error.URLError as e:
            sys.exit(f"Network error: {e.reason}")
    sys.exit("Too many rate-limit responses from Coda. Try again in a few seconds.")


def _post(path: str, body: dict = None) -> dict:
    url = f"{BASE_URL}{path}"
    data = json.dumps(body or {}).encode()
    req = urllib.request.Request(
        url, data=data,
        headers={"Authorization": f"Bearer {_token()}", "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read())
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors="replace")
        sys.exit(f"API error {e.code}: {body}")


def extract_doc_id(url_or_id: str) -> str:
    # Strip anything after # (page anchors)
    url_or_id = url_or_id.split("#")[0].rstrip("/")
    if "coda.io" in url_or_id:
        # Try _d{id} pattern first (most common)
        match = _DOC_ID_RE.search(url_or_id)
        if match:
            doc_id = match.group(1)
            print(f"[debug] Extracted doc ID: {doc_id}", file=sys.stderr)
            return doc_id
        # Fall back to last path segment
        last = url_or_id.rstrip("/").split("/")[-1]
        print(f"[debug] Using last URL segment as doc ID: {last}", file=sys.stderr)
        return last
    return url_or_id


def fetch_pages(doc_id: str, page_filter: str = None) -> list:
    resp = _get(f"/docs/{doc_id}/pages")
    pages = resp.get("items", [])
    if page_filter:
        pages = [p for p in pages if page_filter.lower() in p.get("name", "").lower()]
    return pages


def export_page_content(doc_id: str, page_id: str) -> str:
    resp = _post(f"/docs/{doc_id}/pages/{page_id}/export", {"outputFormat": "markdown"})
    request_id = resp.get("id") or resp.get("requestId")
    if not request_id:
        return "[Export failed: no request ID returned]"
    for _ in range(30):
        time.sleep(2)
        status = _get(f"/docs/{doc_id}/pages/{page_id}/export/{request_id}")
        if status.get("status") == "complete":
            download_url = status.get("downloadLink", "")
            if not download_url:
                return "[Export complete but no download link]"
            try:
                with urllib.request.urlopen(download_url, timeout=30) as r:
                    return r.read().decode("utf-8", errors="replace")
            except Exception as e:
                return f"[Download failed: {e}]"
        if status.get("status") == "failed":
            return f"[Export failed: {status.get('error', 'unknown')}]"
    return "[Export timed out after 60 seconds]"


def fetch_tables(doc_id: str) -> list:
    return _get(f"/docs/{doc_id}/tables").get("items", [])


def fetch_table_data(doc_id: str, table_id: str) -> dict:
    columns = _get(f"/docs/{doc_id}/tables/{table_id}/columns").get("items", [])
    col_map = {c["id"]: c.get("name", c["id"]) for c in columns}
    raw_rows = _get(
        f"/docs/{doc_id}/tables/{table_id}/rows",
        params={"valueFormat": "simpleWithArrays", "limit": "500"},
    ).get("items", [])
    rows = [
        {col_map.get(k, k): v for k, v in row.get("values", {}).items()}
        for row in raw_rows
    ]
    return {"columns": [c.get("name", c["id"]) for c in columns], "rows": rows}


def table_to_markdown(name: str, data: dict) -> str:
    cols, rows = data["columns"], data["rows"]
    if not cols:
        return f"### {name}\n_Empty table_\n"
    lines = [
        f"### {name}",
        "| " + " | ".join(cols) + " |",
        "| " + " | ".join("---" for _ in cols) + " |",
    ]
    for row in rows:
        cells = [str(row.get(c, "")).replace("\n", " ").replace("|", "\\|") for c in cols]
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Fetch read-only content from a Coda doc.")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--doc-url", help="Full coda.io document URL")
    group.add_argument("--doc-id", help="Raw Coda doc ID")
    parser.add_argument("--page", help="Only fetch pages whose name contains this string (case-insensitive)")
    parser.add_argument("--pages-only", action="store_true", help="Skip tables")
    parser.add_argument("--tables-only", action="store_true", help="Skip page prose")
    args = parser.parse_args()

    doc_id = extract_doc_id(args.doc_url if args.doc_url else args.doc_id)

    doc_info = _get(f"/docs/{doc_id}")
    print(f"# Doc: {doc_info.get('name', doc_id)}\n")

    if not args.tables_only:
        pages = fetch_pages(doc_id, args.page)
        if pages:
            print("## Pages\n")
            for page in pages:
                print(f"### {page.get('name', page['id'])}\n")
                print(export_page_content(doc_id, page["id"]))
                print("\n---\n")
        else:
            print(f"_No pages found{f' matching \"{args.page}\"' if args.page else ''}._\n")

    if not args.pages_only:
        tables = fetch_tables(doc_id)
        if tables:
            print("## Tables\n")
            for table in tables:
                data = fetch_table_data(doc_id, table["id"])
                print(table_to_markdown(table.get("name", table["id"]), data))
                print()


if __name__ == "__main__":
    main()
