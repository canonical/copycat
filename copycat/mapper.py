import os
import re
import json
import anthropic

_KNOWLEDGE_BASE = """
Available Vanilla Framework patterns and when to use each:

hero
  - The very first section of the page (H1 heading)
  - Main value proposition, tagline, introductory copy
  - May have a primary CTA button and a short subtitle
  - Example: "Ubuntu for Enterprise — The world's #1 open source OS"

basic-section
  - Content-heavy sections: paragraphs, bullet lists, feature explanations
  - H2 or H3 headings with descriptive body text or lists
  - Default choice when no other pattern fits better
  - Example: "Why Ubuntu? — Reliable, secure, and open source [bullet list]"

cta-section
  - Short sections whose primary purpose is driving one user action
  - Minimal text, one clear button/link
  - "Get started", "Download", "Contact us", "Try for free" sections
  - Example: "Ready to get started? — [Download Ubuntu]"

resources
  - Sections listing 3 or more comparable, discrete items
  - Product listings, use cases, feature comparisons, partner logos
  - Content naturally fits a card grid layout
  - Example: "Our products — Ubuntu Server | Ubuntu Desktop | Ubuntu Core"
"""

_SYSTEM_PROMPT = f"""You are a web page layout expert for canonical.com.
You map sections of a product/marketing document to Vanilla Framework design patterns.

{_KNOWLEDGE_BASE}

Rules:
- The FIRST section should almost always be "hero".
- Use "cta-section" only when the section's primary purpose is a link or button.
- Use "resources" when the section lists 3+ comparable items.
- Default to "basic-section" for general content.
- Extract content faithfully — do NOT invent content not present in the section.
- Respond with valid JSON only. No markdown fences, no explanation, just the JSON array.
"""

_USER_PROMPT_TEMPLATE = """Map these document sections to Vanilla Framework patterns.

Sections:
{sections_json}

Return a JSON array — one object per section — with these fields:
  section_id   : string  (copy from input)
  heading      : string  (copy from input)
  pattern      : "hero" | "basic-section" | "cta-section" | "resources"
  reasoning    : string  (one sentence: why this pattern fits)
  data         : object  (content fields, see schema below)

Data schema per pattern:
  hero         : {{ title, subtitle?, body?, cta_primary_text?, cta_primary_link? }}
  basic-section: {{ title, body?, list_items? }}
  cta-section  : {{ title?, body?, cta_primary_text, cta_primary_link?,
                    cta_secondary_text?, cta_secondary_link? }}
  resources    : {{ title, resources: [{{ title, description, link?, link_text? }}] }}

All fields are strings unless marked as arrays. Omit a field (don't include the key)
rather than setting it to null or an empty string.
"""


def map_sections_to_patterns(sections: list[dict]) -> list[dict]:
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise ValueError("ANTHROPIC_API_KEY is not set in the environment.")

    # AI_MODEL lets you swap models without touching code (e.g. claude-opus-4-7, claude-haiku-4-5)
    model = os.environ.get("AI_MODEL", "claude-sonnet-4-6")

    client = anthropic.Anthropic(api_key=api_key)

    response = client.messages.create(
        model=model,
        max_tokens=4096,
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
