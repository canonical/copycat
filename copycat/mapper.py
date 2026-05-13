import os
import re
import json
import logging
from pathlib import Path
from openai import OpenAI

logger = logging.getLogger(__name__)

_PATTERNS_DOC = (Path(__file__).resolve().parent.parent / "docs" / "vanilla-pattern-review.md").read_text()

_SYSTEM_PROMPT = f"""You are a Vanilla Framework pattern reviewer for canonical.com.
You review parsed copy doc sections and assign each one the best Vanilla Framework pattern and variant.

{_PATTERNS_DOC}

---

Your output rules:
1. Run through the application workflow described above for each section.
2. For each section, determine the best pattern and variant, citing heuristic IDs where relevant.
3. If a section already has a pattern from the copy doc template, respect it unless a heuristic clearly overrides it.
4. Skip "metadata" sections — they are not page content.
5. Respond with valid JSON only. No markdown fences, no explanation outside the JSON.

Output format — a JSON array, one object per section:
{{
  "section_id": "<from input>",
  "heading": "<from input>",
  "pattern": "hero" | "basic-section" | "cta-section" | "resources" | "equal-heights-row",
  "variant": "<best variant for this pattern, e.g. 'signpost', '50/50', 'full-width', etc.>",
  "reasoning": "<1-2 sentences citing heuristic IDs if suggesting any change, or confirming the section is fine>",
  "data": {{}}
}}

Data schema per pattern (fill from the section content):
  hero              : {{ title, subtitle?, body?, cta_primary_text?, cta_primary_link?, cta_secondary_text?, cta_secondary_link?, logo_url?, image_url? }}
  basic-section     : {{ title, body?, list_items?, image_url?, image_alt?, cta_text?, cta_link? }}
  cta-section       : {{ title, body?, cta_primary_text, cta_primary_link?, cta_secondary_text?, cta_secondary_link? }}
  resources         : {{ title, body?, resources: [{{ title, description, link?, link_text?, image_url? }}] }}
  equal-heights-row : {{ title, body?, items: [{{ title, body?, link_text?, link_url?, image_url? }}] }}

Omit a key rather than setting it to null or empty string.
"""

_VALID_PATTERNS = {"hero", "basic-section", "cta-section", "resources", "equal-heights-row", "metadata"}

_USER_PROMPT_TEMPLATE = """Review these parsed copy doc sections and assign each the best Vanilla Framework pattern and variant.

Sections:
{sections_json}
"""


def review_sections(sections: list[dict]) -> list[dict]:
    api_key = os.environ.get("OPENROUTER_API_KEY") or os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        logger.warning("No API key set, falling back to copy doc patterns")
        return _fallback_review(sections, "No API key configured")

    model = os.environ.get("AI_MODEL", "z-ai/glm-5.1")
    client = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=api_key)

    sections_for_prompt = _build_prompt_sections(sections)

    try:
        raw = _call_model(client, model, sections_for_prompt)
    except Exception as exc:
        logger.warning("AI call failed: %s — falling back", exc)
        return _fallback_review(sections, str(exc))

    try:
        reviewed = _parse_response(raw, sections)
    except Exception as exc:
        logger.warning("AI response parsing failed: %s — falling back", exc)
        return _fallback_review(sections, str(exc))

    return reviewed


def _build_prompt_sections(sections: list[dict]) -> list[dict]:
    result = []
    for s in sections:
        entry = {
            "section_id": s.get("id", ""),
            "heading": s.get("heading", ""),
            "pattern": s.get("pattern", ""),
        }
        if s.get("data"):
            entry["data"] = s["data"]
        if s.get("paragraphs"):
            entry["paragraphs"] = s["paragraphs"]
        if s.get("list_items"):
            entry["list_items"] = s["list_items"]
        if s.get("resources"):
            entry["resources"] = s["resources"]
        if s.get("metadata"):
            entry["metadata"] = s["metadata"]
        if s.get("links"):
            entry["links"] = s["links"]
        result.append(entry)
    return result


def _call_model(client: OpenAI, model: str, sections: list[dict]) -> str:
    for attempt in range(3):
        max_tok = 4096 if attempt == 0 else 8192
        response = client.chat.completions.create(
            model=model,
            max_tokens=max_tok,
            temperature=0.1,
            messages=[
                {"role": "system", "content": _SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": _USER_PROMPT_TEMPLATE.format(
                        sections_json=json.dumps(sections, indent=2)
                    ),
                },
            ],
        )

        choice = response.choices[0]
        raw = choice.message.content

        if raw is None:
            if choice.finish_reason == "content_filter":
                raise ValueError("Response filtered by safety system")
            if attempt < 2:
                continue
            raise ValueError("Empty response from model")

        if choice.finish_reason == "length":
            raw = _repair_truncated_json(raw)

        return raw

    raise ValueError("All attempts failed")


def _repair_truncated_json(text: str) -> str:
    text = text.strip()
    text = re.sub(r"^```(?:json)?\s*", "", text)
    text = re.sub(r"\s*```$", "", text)
    open_brackets = 0
    in_string = False
    escape = False
    for ch in text:
        if escape:
            escape = False
            continue
        if ch == '\\':
            escape = True
            continue
        if ch == '"':
            in_string = not in_string
            continue
        if in_string:
            continue
        if ch in ('{', '['):
            open_brackets += 1
        elif ch in ('}', ']'):
            open_brackets -= 1
    if in_string:
        text += '"'
    text += ']' * max(0, open_brackets)
    try:
        json.loads(text)
        return text
    except json.JSONDecodeError:
        pass
    arr_start = text.find('[')
    if arr_start >= 0:
        partial = text[arr_start:]
        if in_string:
            partial += '"'
        partial += ']' * max(0, open_brackets)
        try:
            json.loads(partial)
            return partial
        except json.JSONDecodeError:
            pass
    raise ValueError("Truncated response could not be repaired")


def _parse_response(raw: str, original_sections: list[dict]) -> list[dict]:
    raw = raw.strip()
    raw = re.sub(r"^```(?:json)?\s*", "", raw)
    raw = re.sub(r"\s*```$", "", raw)

    arr_start = raw.find('[')
    if arr_start > 0:
        raw = raw[arr_start:]
    elif arr_start < 0:
        obj_start = raw.find('{')
        if obj_start >= 0:
            raw = '[' + raw[obj_start:] + ']'

    reviewed = json.loads(raw)

    if not isinstance(reviewed, list):
        reviewed = [reviewed]

    original_map = {s.get("id", ""): s for s in original_sections}

    result = []
    seen_ids = set()
    for item in reviewed:
        if not isinstance(item, dict):
            continue

        sid = item.get("section_id", "")
        orig = original_map.get(sid, {})

        pattern = item.get("pattern", "")
        if pattern not in _VALID_PATTERNS:
            pattern = orig.get("pattern", "basic-section")
            if pattern not in _VALID_PATTERNS:
                pattern = "basic-section"

        data = item.get("data")
        if not data or not isinstance(data, dict):
            data = orig.get("data", {})

        result.append({
            "section_id": sid,
            "heading": item.get("heading") or orig.get("heading", ""),
            "pattern": pattern,
            "variant": item.get("variant", ""),
            "reasoning": item.get("reasoning", ""),
            "data": data,
        })
        seen_ids.add(sid)

    for s in original_sections:
        sid = s.get("id", "")
        if sid not in seen_ids and s.get("pattern") != "metadata":
            result.append({
                "section_id": sid,
                "heading": s.get("heading", ""),
                "pattern": s.get("pattern", "basic-section"),
                "variant": "",
                "reasoning": "(agent did not review this section — using copy doc pattern)",
                "data": s.get("data", {}),
            })

    return result


def _fallback_review(sections: list[dict], reason: str) -> list[dict]:
    result = []
    for s in sections:
        if s.get("pattern") == "metadata":
            result.append({
                "section_id": s.get("id", ""),
                "heading": s.get("heading", ""),
                "pattern": "metadata",
                "variant": "",
                "reasoning": f"AI review unavailable ({reason}) — using copy doc pattern",
                "data": s.get("data", {}),
            })
            continue
        result.append({
            "section_id": s.get("id", ""),
            "heading": s.get("heading", ""),
            "pattern": s.get("pattern", "basic-section"),
            "variant": "",
            "reasoning": f"AI review unavailable ({reason}) — using copy doc pattern",
            "data": s.get("data", {}),
        })
    return result
