import html as _html
from collections import defaultdict

PATTERNS = {"hero", "basic-section", "cta-section", "resources"}


def _e(value: str | None) -> str:
    """HTML-escape a value, returning empty string for None."""
    return _html.escape(str(value)) if value else ""


def _button(text: str | None, href: str | None, modifier: str = "positive") -> str:
    if not text:
        return ""
    url = _e(href) or "#"
    return f'<a href="{url}" class="p-button--{modifier}">{_e(text)}</a>'


# ── Basic-section block renderers ─────────────────────────────────────


def _render_block_list(block: dict) -> str:
    style = (block.get("style") or "bullet").lower()
    items = block.get("items") or []
    if not items:
        return ""
    if style == "numbered":
        lis = "\n          ".join(f"<li>{_e(i)}</li>" for i in items)
        return f"<ol>\n          {lis}\n        </ol>"
    if style == "status":
        lis = "\n          ".join(
            f'<li class="p-list__item is-ticked">{_e(i)}</li>' for i in items
        )
        return f'<ul class="p-list">\n          {lis}\n        </ul>'
    # bullet (default)
    lis = "\n          ".join(f"<li>{_e(i)}</li>" for i in items)
    return f"<ul>\n          {lis}\n        </ul>"


def _render_block_code(block: dict) -> str:
    language = block.get("language") or ""
    content = _html.escape(block.get("content") or "")
    lang_attr = f' class="language-{_e(language)}"' if language else ""
    return f"<pre><code{lang_attr}>{content}</code></pre>"


_NOTIFICATION_MODIFIER = {
    "information": "information",
    "success": "positive",
    "caution": "caution",
    "negative": "negative",
}


def _render_block_notification(block: dict) -> str:
    ntype = (block.get("notification_type") or "information").lower()
    modifier = _NOTIFICATION_MODIFIER.get(ntype, "information")
    text = _e(block.get("text") or "")
    return (
        f'<div class="p-notification--{modifier}">\n'
        f'          <div class="p-notification__content">\n'
        f'            <p class="p-notification__message">{text}</p>\n'
        f"          </div>\n"
        f"        </div>"
    )


def _render_block_cta(block: dict) -> str:
    primary = _button(block.get("primary_text"), block.get("primary_link"))
    secondary = _button(
        block.get("secondary_text"), block.get("secondary_link"), modifier="neutral"
    )
    link_text = _e(block.get("link_text"))
    link_href = _e(block.get("link_href") or "#")
    link_html = f'<a href="{link_href}">{link_text}</a>' if link_text else ""
    if not any([primary, secondary, link_html]):
        return ""
    return (
        f'<div class="p-cta-block">\n'
        f"          {primary}\n"
        f"          {secondary}\n"
        f"          {link_html}\n"
        f"        </div>"
    )


_BLOCK_RENDERERS = {
    "list": _render_block_list,
    "code": _render_block_code,
    "notification": _render_block_notification,
    "cta": _render_block_cta,
}


def _render_blocks(blocks: list) -> str:
    parts = []
    for b in blocks:
        btype = (b.get("type") or "").lower()
        renderer = _BLOCK_RENDERERS.get(btype)
        if renderer:
            rendered = renderer(b)
            if rendered:
                parts.append(rendered)
    return "\n        ".join(parts)


# ── Pattern renderers ─────────────────────────────────────────────────


def _render_hero(data: dict, variant: str = "") -> str:
    title = _e(data.get("title"))
    subtitle = _e(data.get("subtitle"))
    body = _e(data.get("body"))
    cta = _button(data.get("cta_primary_text"), data.get("cta_primary_link"))

    subtitle_html = f'<p class="p-heading--4">{subtitle}</p>' if subtitle else ""
    body_html = f"<p>{body}</p>" if body else ""

    if "fallback" in variant:
        # Heading + subtitle span full width; body + CTA in a narrower row below.
        return f"""  <section class="p-section--hero">
    <div class="row">
      <div class="col-12">
        <h1>{title}</h1>
        {subtitle_html}
      </div>
    </div>
    <div class="row">
      <div class="col-6">
        {body_html}
        {cta}
      </div>
    </div>
  </section>"""

    # default / full-width — 50/50 with empty right col (image placeholder)
    return f"""  <section class="p-section--hero">
    <div class="row row--50-50">
      <div class="col">
        <h1>{title}</h1>
        {subtitle_html}
        {body_html}
        {cta}
      </div>
      <div class="col"></div>
    </div>
  </section>"""


def _render_basic_section(data: dict, variant: str = "") -> str:
    title = _e(data.get("title"))
    body = _e(data.get("body"))

    blocks = data.get("blocks") or []
    # Legacy fallback: plain list_items renders as a bullet list block
    if not blocks and data.get("list_items"):
        blocks = [{"type": "list", "style": "bullet", "items": data["list_items"]}]

    body_html = f"<p>{body}</p>" if body else ""
    blocks_html = _render_blocks(blocks)

    if "full" in variant:
        return f"""  <section class="p-section">
    <div class="u-fixed-width">
      <hr class="p-rule" />
      <h2>{title}</h2>
      {body_html}
      {blocks_html}
    </div>
  </section>"""

    # default: 50/50 — title left, content right
    return f"""  <section class="p-section">
    <div class="u-fixed-width">
      <hr class="p-rule" />
    </div>
    <div class="row row--50-50">
      <div class="col">
        <h2>{title}</h2>
      </div>
      <div class="col">
        {body_html}
        {blocks_html}
      </div>
    </div>
  </section>"""


def _render_cta_section(data: dict, variant: str = "") -> str:
    title = _e(data.get("title"))
    body = _e(data.get("body"))
    primary = _button(data.get("cta_primary_text"), data.get("cta_primary_link"))
    secondary = _button(
        data.get("cta_secondary_text"),
        data.get("cta_secondary_link"),
        modifier="neutral",
    )

    title_html = f"<h2>{title}</h2>" if title else ""
    body_html = f"<p>{body}</p>" if body else ""

    if "25" in variant:
        # 25/75: title left quarter, body + buttons right three-quarters
        buttons_html = (
            f"<div>{primary}\n          {secondary}</div>"
            if primary or secondary else ""
        )
        return f"""  <section class="p-section">
    <div class="u-fixed-width">
      <hr class="p-rule" />
    </div>
    <div class="row">
      <div class="col-3">
        {title_html}
      </div>
      <div class="col-9">
        {body_html}
        {buttons_html}
      </div>
    </div>
  </section>"""

    # default: full-width with CTA block
    return f"""  <section class="p-section">
    <div class="u-fixed-width">
      <hr class="p-rule" />
      <div class="p-cta-block">
        {title_html}
        {body_html}
        <div>
          {primary}
          {secondary}
        </div>
      </div>
    </div>
  </section>"""


def _resource_card(r: dict) -> str:
    r_title = _e(r.get("title"))
    r_desc = _e(r.get("description"))
    r_link = r.get("link")
    r_link_text = _e(r.get("link_text") or "Learn more")
    link_html = (
        f'<a href="{_e(r_link)}">{r_link_text} &rsaquo;</a>' if r_link else ""
    )
    return f"""      <div class="col-3 col-medium-2">
        <div class="p-card">
          <div class="p-card__content">
            <h3 class="p-heading--5">{r_title}</h3>
            <p>{r_desc}</p>
            {link_html}
          </div>
        </div>
      </div>"""


def _render_resources(data: dict, variant: str = "") -> str:
    title = _e(data.get("title"))
    resources = data.get("resources") or []

    header = f"""  <div class="u-fixed-width">
      <hr class="p-rule" />
      <h2>{title}</h2>
    </div>"""

    if "categor" in variant and "without" not in variant:
        # Group cards by their optional "category" field
        groups: dict[str, list] = defaultdict(list)
        order: list[str] = []
        for r in resources:
            cat = r.get("category") or ""
            if cat not in groups:
                order.append(cat)
            groups[cat].append(r)

        sections_html = []
        for cat in order:
            cat_heading = (
                f'    <div class="u-fixed-width"><h3>{_e(cat)}</h3></div>\n'
                if cat else ""
            )
            cards = "\n".join(_resource_card(r) for r in groups[cat])
            sections_html.append(
                f"{cat_heading}    <div class=\"row\">\n{cards}\n    </div>"
            )

        return f"""  <section class="p-section">
{header}
{"".join(sections_html)}
  </section>"""

    # default: without categories
    cards_html = "\n".join(_resource_card(r) for r in resources)
    return f"""  <section class="p-section">
{header}
    <div class="row">
{cards_html}
    </div>
  </section>"""


_RENDERERS = {
    "hero": _render_hero,
    "basic-section": _render_basic_section,
    "cta-section": _render_cta_section,
    "resources": _render_resources,
}


def render_section(section: dict) -> str:
    pattern = section.get("pattern", "basic-section")
    variant = (section.get("variant") or "").lower()
    data = section.get("data") or {}
    renderer = _RENDERERS.get(pattern, _render_basic_section)
    return renderer(data, variant)


def generate_page(sections: list[dict], page_title: str = "Generated Page") -> str:
    title_escaped = _e(page_title)
    body = "\n\n".join(render_section(s) for s in sections)

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{title_escaped}</title>
  <link
    rel="stylesheet"
    href="https://unpkg.com/vanilla-framework/build/vanilla.min.css"
  />
</head>
<body>
  <main id="main-content">

{body}

  </main>
</body>
</html>
"""
