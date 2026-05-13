import os
import re
import json
from pathlib import Path
from openai import OpenAI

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

_USER_PROMPT_TEMPLATE = """Review these parsed copy doc sections and assign each the best Vanilla Framework pattern and variant.

Sections:
{sections_json}
"""


def review_sections(sections: list[dict]) -> list[dict]:
    api_key = os.environ.get("OPENROUTER_API_KEY") or os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise ValueError("OPENROUTER_API_KEY (or ANTHROPIC_API_KEY) is not set in the environment.")

    model = os.environ.get("AI_MODEL", "z-ai/glm-5.1")

    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key,
    )

    sections_for_prompt = []
    for s in sections:
        entry = {
            "section_id": s.get("id", ""),
            "heading": s.get("heading", ""),
            "pattern": s.get("pattern", ""),
            "paragraphs": s.get("paragraphs", []),
            "list_items": s.get("list_items", []),
            "links": s.get("links", []),
        }
        if s.get("data"):
            entry["data"] = s["data"]
        if s.get("resources"):
            entry["resources"] = s["resources"]
        if s.get("metadata"):
            entry["metadata"] = s["metadata"]
        sections_for_prompt.append(entry)

    response = client.chat.completions.create(
        model=model,
        max_tokens=8192,
        temperature=0.2,
        messages=[
            {"role": "system", "content": _SYSTEM_PROMPT},
            {
                "role": "user",
                "content": _USER_PROMPT_TEMPLATE.format(
                    sections_json=json.dumps(sections_for_prompt, indent=2)
                ),
            },
        ],
    )

    raw = response.choices[0].message.content.strip()
    raw = re.sub(r"^```(?:json)?\s*", "", raw)
    raw = re.sub(r"\s*```$", "", raw)

    return json.loads(raw)
