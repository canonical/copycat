import os
import re
import json
from pathlib import Path
import anthropic

_REVIEW_DOC = (
    Path(__file__).parent.parent / "docs" / "vanilla-pattern-review.md"
).read_text(encoding="utf-8")

_SYSTEM_PROMPT = f"""You are a web page layout expert for canonical.com.
You map sections of a product/marketing document to Vanilla Framework design patterns,
following the review instructions and heuristics below.

{_REVIEW_DOC}

---

Generator constraints:
The page generator currently supports these patterns: hero, basic-section, cta-section, resources.
If the review recommends a pattern outside this set (e.g. equal-heights, tiered-list,
divided-section), set "pattern" to the closest supported fallback (usually basic-section)
and set "ideal_pattern" to your actual recommendation so the PM knows.
Respond with valid JSON only — no markdown fences, no explanation.
"""

_USER_PROMPT_TEMPLATE = """Map these document sections to Vanilla Framework patterns.
Follow the application workflow: run hard rules first, then content-fit, replacement,
variant, and pitfall heuristics. Apply composition heuristics after all sections.

Sections:
{sections_json}

Return a JSON array — one object per section:

  section_id    : string    (copy from input)
  heading       : string    (copy from input)
  pattern       : "hero" | "basic-section" | "cta-section" | "resources"
                  (the pattern the generator will render)
  ideal_pattern : string    (what the design system recommends; same as pattern when
                  the recommended pattern is supported)
  variant       : string    (recommended variant, e.g. "50/50", "full-width",
                  "with categories"; omit this key if the default variant is fine)
  reasoning     : string    (one sentence: why this pattern fits)
  heuristics    : string[]  (IDs that were checked or applied, e.g. ["H-001", "V-001"])
  issues        : string[]  (content or composition problems found; empty array if fine)
  data          : object    (content fields per pattern below)

Data schema per pattern:
  hero         : {{ title, subtitle?, body?, cta_primary_text?, cta_primary_link? }}
  basic-section: {{ title, body?,
                    blocks?: [
                      {{ type: "list", style?: "bullet"|"numbered"|"status", items: string[] }}
                      {{ type: "code", language?: string, content: string }}
                      {{ type: "notification", notification_type?: "information"|"success"|"caution"|"negative", text: string }}
                      {{ type: "cta", primary_text?, primary_link?, secondary_text?, secondary_link?, link_text?, link_href? }}
                    ] }}
  cta-section  : {{ title?, body?, cta_primary_text, cta_primary_link?,
                    cta_secondary_text?, cta_secondary_link? }}
  resources    : {{ title, resources: [{{ title, description, link?, link_text?, category? }}] }}
                  (set category on each item when variant is "with categories")

Omit any field rather than setting it to null or an empty string.
"""


def map_sections_to_patterns(sections: list[dict]) -> list[dict]:
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise ValueError("ANTHROPIC_API_KEY is not set in the environment.")

    model = os.environ.get("AI_MODEL", "claude-sonnet-4-6")

    client = anthropic.Anthropic(api_key=api_key)

    response = client.messages.create(
        model=model,
        max_tokens=8096,
        system=_SYSTEM_PROMPT,
        messages=[
            {
                "role": "user",
                "content": _USER_PROMPT_TEMPLATE.format(
                    sections_json=json.dumps(sections, indent=2)
                ),
            }
        ],
    )

    raw = response.content[0].text.strip()

    # Strip accidental markdown code fences
    raw = re.sub(r"^```(?:json)?\s*", "", raw)
    raw = re.sub(r"\s*```$", "", raw)

    return json.loads(raw)
