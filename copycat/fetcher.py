import re
import requests

# Google Docs URLs look like: https://docs.google.com/document/d/{DOC_ID}/edit
_DOC_ID_RE = re.compile(r"docs\.google\.com/document/d/([a-zA-Z0-9_-]+)")


def _export_url(url: str) -> str:
    match = _DOC_ID_RE.search(url)
    if not match:
        raise ValueError(
            "Not a valid Google Docs URL. "
            "Expected: https://docs.google.com/document/d/<id>/..."
        )
    doc_id = match.group(1)
    return f"https://docs.google.com/document/d/{doc_id}/export?format=html"


def fetch_google_doc(url: str) -> str:
    """Fetch a publicly-shared Google Doc as HTML."""
    export_url = _export_url(url)
    try:
        resp = requests.get(export_url, timeout=15, allow_redirects=True)
    except requests.RequestException as e:
        raise ValueError(f"Failed to fetch document: {e}") from e

    if resp.status_code in (401, 403):
        raise ValueError(
            "Document is not publicly accessible. "
            "In Google Docs, click Share → 'Anyone with the link' → Viewer."
        )
    resp.raise_for_status()
    return resp.text
