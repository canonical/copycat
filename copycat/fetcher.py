import json
import logging
import re
from pathlib import Path

from google.oauth2 import service_account
from googleapiclient.discovery import build
from google.auth.transport.requests import Request as GoogleRequest
import requests as http_requests

logger = logging.getLogger(__name__)

_DOC_ID_RE = re.compile(r"docs\.google\.com/document/d/([a-zA-Z0-9_-]+)")
_TAB_ID_RE = re.compile(r"[?&]tab=([a-zA-Z0-9._-]+)")

_SCOPES = ["https://www.googleapis.com/auth/documents.readonly"]


def _get_credentials():
    """Load service account credentials from env var or file path."""
    sa_json = _get_service_account_info()
    if not sa_json:
        raise ValueError(
            "Google service account not configured. "
            "Set GOOGLE_SERVICE_ACCOUNT_JSON to the JSON string "
            "or GOOGLE_SERVICE_ACCOUNT_FILE to the file path."
        )
    if isinstance(sa_json, str):
        sa_json = json.loads(sa_json)
    return service_account.Credentials.from_service_account_info(
        sa_json, scopes=_SCOPES
    )


def _get_service_account_info():
    import os

    sa_json = os.environ.get("GOOGLE_SERVICE_ACCOUNT_JSON", "").strip()
    if sa_json:
        logger.debug("Using service account from GOOGLE_SERVICE_ACCOUNT_JSON env var")
        return sa_json

    sa_file = os.environ.get("GOOGLE_SERVICE_ACCOUNT_FILE", "").strip()
    if sa_file:
        path = Path(sa_file)
        if path.exists():
            logger.debug("Loading service account from file: %s", sa_file)
            return path.read_text()
        raise ValueError(f"Service account file not found: {sa_file}")

    return None


def _extract_doc_id(url: str) -> str:
    match = _DOC_ID_RE.search(url)
    if not match:
        raise ValueError(
            "Not a valid Google Docs URL. "
            "Expected: https://docs.google.com/document/d/<id>/..."
        )
    return match.group(1)


def _extract_tab_id(url: str) -> str | None:
    """Extract the tab ID from a Google Docs URL if present."""
    match = _TAB_ID_RE.search(url)
    return match.group(1) if match else None


def fetch_google_doc(url: str) -> dict:
    """
    Fetch a Google Doc using the Docs API with a service account.

    If the URL contains a ?tab= parameter, fetches that specific tab.
    Otherwise, fetches the default (first) tab content.

    Returns a dict with:
      - title: document or tab title
      - body: the tab's body content
      - lists: list style info
      - inline_objects: inline objects (images)
      - tab_id: the tab ID used
      - all_tabs: list of {tab_id, title} for all tabs in the doc
    """
    doc_id = _extract_doc_id(url)
    requested_tab_id = _extract_tab_id(url)
    logger.debug("Extracted doc ID: %s, tab ID: %s", doc_id, requested_tab_id)

    creds = _get_credentials()
    creds.refresh(GoogleRequest())

    headers = {"Authorization": f"Bearer {creds.token}"}

    api_url = f"https://docs.googleapis.com/v1/documents/{doc_id}?includeTabsContent=true"
    logger.debug("Calling Google Docs API: %s", api_url)
    resp = http_requests.get(api_url, headers=headers, timeout=15)
    resp.raise_for_status()
    data = resp.json()

    logger.debug("API response received. Document title: %s", data.get("title", "<unknown>"))

    tabs = data.get("tabs", [])
    all_tabs = []
    for tab in tabs:
        props = tab.get("tabProperties", {})
        all_tabs.append({
            "tab_id": props.get("tabId", ""),
            "title": props.get("title", ""),
        })

    if not tabs:
        logger.debug("No tabs in response, using document body directly")
        return {
            "title": data.get("title", ""),
            "body": data.get("body", {}),
            "lists": data.get("lists", {}),
            "inline_objects": data.get("inlineObjects", {}),
            "tab_id": None,
            "all_tabs": [],
        }

    selected_tab = None
    if requested_tab_id:
        for tab in tabs:
            props = tab.get("tabProperties", {})
            if props.get("tabId") == requested_tab_id:
                selected_tab = tab
                break
        if not selected_tab:
            available = ", ".join(f"{t['tab_id']}={t['title']}" for t in all_tabs)
            raise ValueError(
                f"Tab '{requested_tab_id}' not found. Available tabs: {available}"
            )
    else:
        selected_tab = tabs[0]

    tab_props = selected_tab.get("tabProperties", {})
    doc_tab = selected_tab.get("documentTab", {})

    logger.debug(
        "Selected tab: id=%s title=%s elements=%d",
        tab_props.get("tabId"),
        tab_props.get("title"),
        len(doc_tab.get("body", {}).get("content", [])),
    )

    return {
        "title": tab_props.get("title", data.get("title", "")),
        "body": doc_tab.get("body", {}),
        "lists": doc_tab.get("lists", data.get("lists", {})),
        "inline_objects": doc_tab.get("inlineObjects", data.get("inlineObjects", {})),
        "tab_id": tab_props.get("tabId"),
        "all_tabs": all_tabs,
    }
