import json
import logging
import re

logger = logging.getLogger(__name__)

HEADING_MAP = {
    "HEADING_1": 1,
    "HEADING_2": 2,
    "HEADING_3": 3,
}

_PATTERN_RE = re.compile(r"^(\w[\w\s-]*?)\s+pattern template$", re.IGNORECASE)


def _read_text_run(element: dict) -> str:
    return element.get("content", "").replace("\n", "")


def _read_paragraph(paragraph: dict) -> str:
    parts = []
    for el in paragraph.get("elements", []):
        if "textRun" in el:
            parts.append(_read_text_run(el["textRun"]))
        elif "inlineObjectElement" in el:
            obj_id = el["inlineObjectElement"].get("inlineObjectId", "")
            parts.append(f"[image:{obj_id}]")
    return "".join(parts).strip()


def _get_heading_level(paragraph: dict) -> int | None:
    style = paragraph.get("paragraphStyle", {})
    named = style.get("namedStyleType", "")
    return HEADING_MAP.get(named)


def _is_bullet(paragraph: dict) -> bool:
    return "bullet" in paragraph


def _extract_links(paragraph: dict) -> list[dict]:
    links = []
    for el in paragraph.get("elements", []):
        tr = el.get("textRun", {})
        text = tr.get("content", "").strip()
        if not text:
            continue
        ts = tr.get("textStyle", {})
        link = ts.get("link", {})
        href = link.get("url") or link.get("headingId")
        if href:
            links.append({"text": text, "href": href})
    return links


def _clean_text(text: str) -> str:
    text = re.sub(r"\[image:[^\]]*\]", "", text)
    text = re.sub(r"^\[col:[^\]]*\]", "", text)
    text = re.sub(r"^—->\s*\[Asset link\]\s*\|\s*\[", "", text)
    text = text.rstrip("]")
    text = re.sub(r"^\[Asset link\]\s*\|\s*\[", "", text)
    text = text.rstrip("]")
    text = re.sub(r"^\[alt-text:\s*", "", text)
    text = text.rstrip("]")
    text = text.strip()
    return text


def _is_layout_hint(text: str) -> bool:
    if not text:
        return True
    low = text.lower().strip()
    if low in ("separator", "images", "image"):
        return True
    if re.match(r"^\[col:", text.strip()):
        return True
    return False


def _is_artifact(text: str) -> bool:
    if not text:
        return True
    text = text.strip()
    if _is_layout_hint(text):
        return True
    if text.startswith("[Asset") or text.startswith("[image") or text.startswith("[alt-text"):
        return True
    if re.match(r"^—->\s*\[Asset link\]", text):
        return True
    return False


def _cell_text(cell: dict) -> str:
    parts = []
    for ce in cell.get("content", []):
        if "paragraph" in ce:
            t = _read_paragraph(ce["paragraph"])
            if t:
                parts.append(t)
    return " ".join(parts).strip()


def _cell_paragraphs(cell: dict) -> list[dict]:
    result = []
    for ce in cell.get("content", []):
        if "paragraph" in ce:
            p = ce["paragraph"]
            text = _read_paragraph(p)
            style = p.get("paragraphStyle", {}).get("namedStyleType", "NORMAL_TEXT")
            result.append({
                "text": text,
                "style": style,
                "heading_level": HEADING_MAP.get(style),
                "is_bullet": _is_bullet(p),
                "links": _extract_links(p),
            })
    return result


def _cell_links(cell: dict) -> list[dict]:
    links = []
    for ce in cell.get("content", []):
        if "paragraph" in ce:
            links.extend(_extract_links(ce["paragraph"]))
    return links


def _extract_asset_marker(text: str) -> str | None:
    m = re.match(r"^—->\s*\[Asset link\]\s*\|\s*\[([^\]]+)\]", text)
    if m:
        return m.group(1).strip()
    return None


def _extract_alt_text(text: str) -> str | None:
    m = re.search(r"\[alt-text:\s*([^\]]+)\]", text)
    if m:
        return m.group(1).strip()
    return None


def _find_heading_in_row(row: dict, min_level: int = 1, max_level: int = 3) -> tuple[str | None, int | None, int]:
    for ci, cell in enumerate(row.get("tableCells", [])):
        for p in _cell_paragraphs(cell):
            if p["heading_level"] and min_level <= p["heading_level"] <= max_level and p["text"].strip():
                return p["text"].strip(), p["heading_level"], ci
    return None, None, -1


def _parse_hero_table(table: dict) -> dict:
    rows = table.get("tableRows", [])
    data = {
        "title": "",
        "subtitle": "",
        "body": "",
        "cta_primary_text": "",
        "cta_primary_link": "",
        "cta_secondary_text": "",
        "cta_secondary_link": "",
        "logo_url": "",
    }

    for ri, row in enumerate(rows):
        cells = row.get("tableCells", [])
        if ri == 0:
            continue

        for ci, cell in enumerate(cells):
            for p in _cell_paragraphs(cell):
                text = p["text"].strip()
                clean = _clean_text(text)
                links = p["links"]

                if _is_artifact(text):
                    asset = _extract_asset_marker(text)
                    if asset and not data["subtitle"]:
                        data["subtitle"] = asset
                    for l in links:
                        if l.get("text") == "Asset link" and not data["logo_url"]:
                            data["logo_url"] = l["href"]
                    continue

                if p["heading_level"] == 1 and not data["title"]:
                    data["title"] = clean

                elif ci == 1 and not p["heading_level"] and len(clean) > 100 and not data["body"]:
                    data["body"] = clean

                elif ci == 1 and not p["heading_level"] and len(clean) <= 100 and links:
                    if not data["cta_primary_text"]:
                        data["cta_primary_text"] = clean
                        data["cta_primary_link"] = links[0]["href"]
                    elif not data["cta_secondary_text"]:
                        data["cta_secondary_text"] = clean
                        data["cta_secondary_link"] = links[0]["href"]

                elif ci == 3 and not p["heading_level"] and clean and links:
                    if not data["cta_secondary_text"]:
                        data["cta_secondary_text"] = clean
                        data["cta_secondary_link"] = links[0]["href"]

    return {
        "id": "section_hero",
        "heading": data["title"],
        "heading_level": 1,
        "pattern": "hero",
        "paragraphs": [],
        "list_items": [],
        "links": [],
        "resources": [],
        "data": data,
    }


def _parse_metadata_table(table: dict) -> dict:
    rows = table.get("tableRows", [])
    metadata = {"title": "", "description": "", "url": ""}

    for ri, row in enumerate(rows):
        cells = row.get("tableCells", [])
        if ri == 0:
            continue
        all_text = []
        for ci in range(1, len(cells)):
            for p in _cell_paragraphs(cells[ci]):
                text = _clean_text(p["text"])
                if text:
                    all_text.append(text)

        for t in all_text:
            if t.startswith("*Page title"):
                metadata["_next"] = "title"
            elif metadata.get("_next") == "title":
                metadata["title"] = t
                metadata["_next"] = None
            elif t.startswith("*Page description"):
                metadata["_next"] = "description"
            elif metadata.get("_next") == "description":
                metadata["description"] = t
                metadata["_next"] = None
            elif t.startswith("*Current or suggested"):
                metadata["_next"] = "url"
            elif metadata.get("_next") == "url":
                metadata["url"] = t
                metadata["_next"] = None

    metadata.pop("_next", None)
    return {
        "id": "section_metadata",
        "heading": metadata.get("title", ""),
        "heading_level": 0,
        "pattern": "metadata",
        "paragraphs": [],
        "list_items": [],
        "links": [],
        "resources": [],
        "metadata": metadata,
    }


def _parse_equal_heights_table(table: dict) -> dict:
    rows = table.get("tableRows", [])
    data = {"title": "", "body": "", "items": []}

    heading_found = False
    for ri, row in enumerate(rows):
        cells = row.get("tableCells", [])
        if ri == 0:
            continue

        col0_raw = _cell_text(cells[0]).strip() if cells else ""

        for ci, cell in enumerate(cells):
            if ci == 0:
                continue
            for p in _cell_paragraphs(cell):
                text = p["text"].strip()
                clean = _clean_text(text)
                if not clean or _is_artifact(text):
                    continue

                if p["heading_level"] == 2 and not data["title"]:
                    data["title"] = clean
                    heading_found = True
                    continue

                if heading_found and not data["body"] and ci >= 5 and not p["heading_level"]:
                    data["body"] = clean
                    continue

                if p["heading_level"] == 3:
                    item_idx = [1, 3, 5, 7].index(ci) if ci in [1, 3, 5, 7] else -1
                    if item_idx >= 0:
                        while len(data["items"]) <= item_idx:
                            data["items"].append({"title": "", "body": "", "link_text": "", "link_url": ""})
                        if not data["items"][item_idx]["title"]:
                            data["items"][item_idx]["title"] = clean

                elif not p["heading_level"] and len(clean) > 60:
                    item_idx = [1, 3, 5, 7].index(ci) if ci in [1, 3, 5, 7] else -1
                    if item_idx >= 0 and item_idx < len(data["items"]):
                        if not data["items"][item_idx]["body"]:
                            data["items"][item_idx]["body"] = clean

                elif not p["heading_level"] and len(clean) <= 60:
                    item_idx = [1, 3, 5, 7].index(ci) if ci in [1, 3, 5, 7] else -1
                    if item_idx >= 0 and item_idx < len(data["items"]):
                        if not data["items"][item_idx]["link_text"]:
                            data["items"][item_idx]["link_text"] = clean
                            for l in p["links"]:
                                if not data["items"][item_idx]["link_url"]:
                                    data["items"][item_idx]["link_url"] = l["href"]

    data["items"] = [i for i in data["items"] if i.get("title")]
    return {
        "id": "section_equal-heights-row",
        "heading": data["title"],
        "heading_level": 2,
        "pattern": "equal-heights-row",
        "paragraphs": [],
        "list_items": [],
        "links": [],
        "resources": [],
        "data": data,
    }


def _parse_basic_section_table(table: dict) -> dict:
    rows = table.get("tableRows", [])
    data = {"title": "", "body": "", "image_url": "", "image_alt": "", "cta_text": "", "cta_link": ""}
    body_parts = []

    for ri, row in enumerate(rows):
        cells = row.get("tableCells", [])
        if ri == 0:
            continue

        col0_raw = _cell_text(cells[0]).strip() if cells else ""

        for ci, cell in enumerate(cells):
            if ci == 0:
                continue
            for p in _cell_paragraphs(cell):
                text = p["text"].strip()
                clean = _clean_text(text)
                links = p["links"]

                if _is_artifact(text):
                    alt = _extract_alt_text(text)
                    if alt and not data["image_alt"]:
                        data["image_alt"] = alt
                    for l in links:
                        if l.get("text") == "Asset link" and not data["image_url"]:
                            data["image_url"] = l["href"]
                    continue

                if p["heading_level"] == 2 and not data["title"]:
                    data["title"] = clean
                    continue

                if ci >= 5 and not p["heading_level"] and clean:
                    if len(clean) > 60:
                        body_parts.append(clean)
                    elif links:
                        if not data["cta_text"]:
                            data["cta_text"] = clean
                            data["cta_link"] = links[0]["href"]

    if body_parts:
        data["body"] = " ".join(body_parts)

    return {
        "id": "section_basic-section",
        "heading": data["title"],
        "heading_level": 2,
        "pattern": "basic-section",
        "paragraphs": [],
        "list_items": [],
        "links": [],
        "resources": [],
        "data": data,
    }


def _parse_resources_table(table: dict) -> dict:
    rows = table.get("tableRows", [])
    data = {"title": "", "body": "", "resources": []}

    current_resource_idx = -1

    for ri, row in enumerate(rows):
        cells = row.get("tableCells", [])
        if ri == 0:
            continue

        col0_raw = _cell_text(cells[0]).strip() if cells else ""

        has_resource_marker = False
        for ci, cell in enumerate(cells):
            if ci == 0:
                continue
            for p in _cell_paragraphs(cell):
                text = p["text"].strip()
                if _extract_asset_marker(text):
                    has_resource_marker = True
                    break
            if has_resource_marker:
                break

        if has_resource_marker:
            current_resource_idx += 1
            resource = {"title": "", "description": "", "link": "", "image_url": ""}
            for ci, cell in enumerate(cells):
                if ci == 0:
                    continue
                for p in _cell_paragraphs(cell):
                    text = p["text"].strip()
                    clean = _clean_text(text)
                    links = p["links"]

                    if _is_artifact(text):
                        asset = _extract_asset_marker(text)
                        for l in links:
                            if l.get("text") == "Asset link" and not resource["image_url"]:
                                resource["image_url"] = l["href"]
                        continue

                    if not clean:
                        continue

                    if p["heading_level"] and not resource["title"]:
                        resource["title"] = clean
                        for l in links:
                            if l.get("text", "").strip() == clean and not resource["link"]:
                                resource["link"] = l["href"]
                    elif not p["heading_level"] and clean and not resource["description"]:
                        resource["description"] = clean

            if resource["title"]:
                data["resources"].append(resource)
        else:
            for ci, cell in enumerate(cells):
                if ci == 0:
                    continue
                for p in _cell_paragraphs(cell):
                    text = p["text"].strip()
                    clean = _clean_text(text)
                    links = p["links"]

                    if _is_artifact(text) or not clean:
                        continue

                    if p["heading_level"] == 2 and not data["title"]:
                        data["title"] = clean
                    elif clean and not data["body"] and not p["heading_level"]:
                        data["body"] = clean
                    elif current_resource_idx >= 0 and current_resource_idx < len(data["resources"]):
                        if not data["resources"][current_resource_idx]["description"]:
                            data["resources"][current_resource_idx]["description"] = clean

    return {
        "id": "section_resources",
        "heading": data["title"],
        "heading_level": 2,
        "pattern": "resources",
        "paragraphs": [],
        "list_items": [],
        "links": [],
        "resources": data["resources"],
        "data": data,
    }


def _parse_cta_table(table: dict) -> dict:
    rows = table.get("tableRows", [])
    data = {"title": "", "body": "", "cta_primary_text": "", "cta_primary_link": "", "cta_secondary_text": "", "cta_secondary_link": ""}

    for ri, row in enumerate(rows):
        cells = row.get("tableCells", [])
        if ri == 0:
            continue

        for ci, cell in enumerate(cells):
            if ci == 0:
                continue
            for p in _cell_paragraphs(cell):
                text = p["text"].strip()
                clean = _clean_text(text)
                links = p["links"]

                if _is_artifact(text) or not clean:
                    continue

                if p["heading_level"] == 2 and not data["title"]:
                    data["title"] = clean
                elif p["heading_level"] == 2 and data["title"] and not data["cta_primary_text"]:
                    data["cta_primary_text"] = clean
                    if links:
                        data["cta_primary_link"] = links[0]["href"]
                elif clean and links:
                    if not data["cta_primary_text"]:
                        data["cta_primary_text"] = clean
                        data["cta_primary_link"] = links[0]["href"]
                    elif not data["cta_secondary_text"]:
                        data["cta_secondary_text"] = clean
                        data["cta_secondary_link"] = links[0]["href"]

    if data["cta_primary_text"] and not data["body"]:
        data["body"] = data["cta_primary_text"]

    return {
        "id": "section_cta",
        "heading": data["title"],
        "heading_level": 2,
        "pattern": "cta-section",
        "paragraphs": [],
        "list_items": [],
        "links": [],
        "resources": [],
        "data": data,
    }


def _parse_generic_table(table: dict, pattern_name: str) -> dict:
    rows = table.get("tableRows", [])
    heading = ""
    heading_level = 2
    paragraphs = []
    list_items = []
    links = []
    data = {"title": "", "body": "", "items": []}

    for ri, row in enumerate(rows):
        cells = row.get("tableCells", [])
        if ri == 0:
            continue
        col0 = _cell_text(cells[0]).strip() if cells else ""
        if _is_layout_hint(col0):
            continue

        for ci in range(1, len(cells)):
            for p in _cell_paragraphs(cells[ci]):
                clean = _clean_text(p["text"])
                if not clean or _is_artifact(p["text"]):
                    continue
                if p["heading_level"] and not heading:
                    heading = clean
                    heading_level = p["heading_level"]
                    data["title"] = clean
                elif p["is_bullet"]:
                    list_items.append(clean)
                else:
                    paragraphs.append(clean)
                    if not data["body"]:
                        data["body"] = clean
                links.extend(p["links"])

    return {
        "id": f"section_{pattern_name.lower()}",
        "heading": heading,
        "heading_level": heading_level,
        "pattern": pattern_name.lower(),
        "paragraphs": paragraphs,
        "list_items": list_items,
        "links": links,
        "resources": [],
        "data": data,
    }


_TABLE_PARSERS = {
    "METADATA": _parse_metadata_table,
    "HERO": _parse_hero_table,
    "EQUAL-HEIGHTS-ROW": _parse_equal_heights_table,
    "EQUAL-HEIGHTS": _parse_equal_heights_table,
    "BASIC-SECTION": _parse_basic_section_table,
    "RESOURCES": _parse_resources_table,
    "CALL-TO-ACTION-WITH-LINK": _parse_cta_table,
    "CALL-TO-ACTION-SECTION": _parse_cta_table,
    "CALL-TO-ACTION-BLOCK": _parse_cta_table,
    "CTA": _parse_cta_table,
}


def _parse_table_as_section(table: dict) -> dict | None:
    rows = table.get("tableRows", [])
    if not rows:
        return None

    first_cell_text = _cell_text(rows[0]["tableCells"][0]).strip()
    match = _PATTERN_RE.match(first_cell_text)
    if not match:
        return None

    pattern_name = match.group(1).strip().upper()
    pattern_name = re.sub(r"\s+", "-", pattern_name)

    parser = _TABLE_PARSERS.get(pattern_name)
    if parser:
        return parser(table)

    return _parse_generic_table(table, pattern_name)


def _parse_paragraph_elements(content: list) -> tuple[list[dict], list[dict]]:
    sections: list[dict] = []
    raw_elements: list[dict] = []
    current: dict | None = None
    pre_heading: dict = {
        "id": "section_pre",
        "heading": "(Content before first heading)",
        "heading_level": 0,
        "paragraphs": [],
        "list_items": [],
        "links": [],
    }
    has_pre_heading_content = False

    for idx, element in enumerate(content):
        if "paragraph" not in element:
            seg_type = list(element.keys())[0] if element else "unknown"
            logger.debug("  [%d] Skipping non-paragraph element: %s", idx, seg_type)
            raw_elements.append({"index": idx, "type": seg_type, "skipped": True})
            continue

        para = element["paragraph"]
        heading_level = _get_heading_level(para)
        is_bullet = _is_bullet(para)
        text = _read_paragraph(para)
        links = _extract_links(para)

        named_style = para.get("paragraphStyle", {}).get("namedStyleType", "NORMAL_TEXT")

        raw_elements.append(
            {
                "index": idx,
                "type": "paragraph",
                "namedStyleType": named_style,
                "heading_level": heading_level,
                "is_bullet": is_bullet,
                "text": text[:200],
                "links": links if links else None,
            }
        )

        logger.debug(
            "  [%d] %s lvl=%s bullet=%s text=%r",
            idx, named_style, heading_level, is_bullet, text[:80],
        )

        clean_text = _clean_text(text)

        if heading_level is not None and text:
            if has_pre_heading_content:
                sections.append(pre_heading)
                has_pre_heading_content = False
            if current:
                sections.append(current)
            current = {
                "id": f"section_{len(sections)}",
                "heading": text,
                "heading_level": heading_level,
                "paragraphs": [],
                "list_items": [],
                "links": [],
            }
            logger.debug("    -> New section: %s (H%d)", text, heading_level)

        elif current is not None or has_pre_heading_content:
            target = current if current is not None else pre_heading
            if is_bullet and clean_text:
                target["list_items"].append(clean_text)
                logger.debug("    -> List item: %r", clean_text[:60])
            elif clean_text:
                target["paragraphs"].append(clean_text)
                logger.debug("    -> Paragraph: %r", clean_text[:60])
            if links:
                target["links"].extend(links)
                logger.debug("    -> Links: %s", links)
        else:
            if is_bullet and clean_text:
                pre_heading["list_items"].append(clean_text)
                has_pre_heading_content = True
            elif clean_text:
                pre_heading["paragraphs"].append(clean_text)
                has_pre_heading_content = True
            if links:
                pre_heading["links"].extend(links)
                has_pre_heading_content = True

    if has_pre_heading_content:
        sections.append(pre_heading)
    if current:
        sections.append(current)

    return sections, raw_elements


def parse_sections(document: dict) -> tuple[list[dict], dict]:
    """
    Parse a Google Docs API document resource into sections.

    Handles both paragraph-based docs and table-based copy doc templates.
    Tables with "X pattern template" in the first cell are parsed as sections
    using pattern-specific parsers that extract structured data.

    Returns (sections, debug_info).
    """
    title = document.get("title", "<untitled>")
    logger.debug("Parsing document: %s", title)

    body = document.get("body", {})
    content = body.get("content", [])
    logger.debug("Document body has %d structural elements", len(content))

    all_sections: list[dict] = []
    all_raw: list[dict] = []
    table_sections: list[dict] = []
    pre_table_paragraphs: list[dict] = []
    has_pre_table = False

    for idx, element in enumerate(content):
        if "table" in element:
            table = element["table"]
            rows = len(table.get("tableRows", []))
            first_cell = ""
            if table.get("tableRows") and table["tableRows"][0].get("tableCells"):
                first_cell = _cell_text(table["tableRows"][0]["tableCells"][0])[:100]

            logger.debug("  [%d] TABLE rows=%d first_cell=%r", idx, rows, first_cell)

            all_raw.append({
                "index": idx,
                "type": "table",
                "rows": rows,
                "first_cell": first_cell,
            })

            section = _parse_table_as_section(table)
            if section:
                table_sections.append(section)
                logger.debug("    -> Table section: %s (%s)", section["heading"], section["pattern"])
            continue

        if "paragraph" not in element:
            seg_type = list(element.keys())[0] if element else "unknown"
            logger.debug("  [%d] Skipping: %s", idx, seg_type)
            all_raw.append({"index": idx, "type": seg_type, "skipped": True})
            continue

        para = element["paragraph"]
        text = _read_paragraph(para)
        style = para.get("paragraphStyle", {}).get("namedStyleType", "NORMAL_TEXT")
        is_bullet = _is_bullet(para)
        heading_level = _get_heading_level(para)
        links = _extract_links(para)

        all_raw.append({
            "index": idx,
            "type": "paragraph",
            "namedStyleType": style,
            "heading_level": heading_level,
            "is_bullet": is_bullet,
            "text": text[:200],
            "links": links if links else None,
        })

        clean_text = _clean_text(text)
        if not table_sections and clean_text:
            has_pre_table = True
            pre_table_paragraphs.append({
                "text": clean_text,
                "style": style,
                "heading_level": heading_level,
                "is_bullet": is_bullet,
                "links": links,
            })

    if has_pre_table and not any(
        p.get("heading_level") for p in pre_table_paragraphs
    ):
        intro_section = {
            "id": "section_intro",
            "heading": "(Introduction)",
            "heading_level": 0,
            "pattern": "basic-section",
            "paragraphs": [p["text"] for p in pre_table_paragraphs if not p["is_bullet"]],
            "list_items": [p["text"] for p in pre_table_paragraphs if p["is_bullet"]],
            "links": [l for p in pre_table_paragraphs for l in p.get("links", [])],
            "resources": [],
            "data": {
                "title": "(Introduction)",
                "body": " ".join(p["text"] for p in pre_table_paragraphs if not p["is_bullet"]),
            },
        }
        if intro_section["paragraphs"] or intro_section["list_items"]:
            all_sections.append(intro_section)

    if table_sections:
        all_sections.extend(table_sections)
        logger.debug("Parsed %d table-based sections", len(table_sections))
    else:
        para_sections, _ = _parse_paragraph_elements(content)
        all_sections.extend(para_sections)
        logger.debug("Parsed %d paragraph-based sections", len(para_sections))

    debug = {
        "document_title": title,
        "total_elements": len(content),
        "total_sections": len(all_sections),
        "raw_elements": all_raw,
    }

    logger.debug("Finished parsing. %d sections found.", len(all_sections))

    return all_sections, debug
