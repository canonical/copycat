from urllib.parse import urlparse, parse_qs
from bs4 import BeautifulSoup, Tag

HEADING_TAGS = {"h1", "h2", "h3"}


def _unwrap_google_redirect(href: str) -> str:
    """Google Docs wraps external links in a redirect URL — extract the real target."""
    if "google.com/url" in href:
        params = parse_qs(urlparse(href).query)
        if "q" in params:
            return params["q"][0]
    return href


def parse_sections(html: str) -> list[dict]:
    """
    Split a Google Doc HTML export into sections.

    Each section starts at an H1/H2/H3 heading and collects all
    paragraphs, list items, and links that follow until the next heading.
    """
    soup = BeautifulSoup(html, "lxml")
    body = soup.find("body") or soup

    # Walk every block-level element in document order.
    # Paragraphs nested inside <li> are skipped to avoid double-counting.
    elements = [
        el for el in body.find_all(["h1", "h2", "h3", "p", "ul", "ol"])
        if not (el.name == "p" and el.find_parent(["li"]))
    ]

    sections: list[dict] = []
    current: dict | None = None

    for el in elements:
        if not isinstance(el, Tag):
            continue

        if el.name in HEADING_TAGS:
            text = el.get_text(strip=True)
            if not text:
                continue
            if current:
                sections.append(current)
            current = {
                "id": f"section_{len(sections)}",
                "heading": text,
                "heading_level": int(el.name[1]),
                "paragraphs": [],
                "list_items": [],
                "links": [],
            }

        elif current is not None and el.name == "p":
            text = el.get_text(strip=True)
            if text:
                current["paragraphs"].append(text)
            for a in el.find_all("a", href=True):
                href = _unwrap_google_redirect(a["href"])
                link_text = a.get_text(strip=True)
                if href and link_text and not href.startswith("#"):
                    current["links"].append({"text": link_text, "href": href})

        elif current is not None and el.name in ("ul", "ol"):
            for li in el.find_all("li", recursive=False):
                item = li.get_text(strip=True)
                if item:
                    current["list_items"].append(item)

    if current:
        sections.append(current)

    return sections
