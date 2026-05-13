import html as _html

PATTERNS = {"hero", "basic-section", "cta-section", "resources"}


def _e(value: str | None) -> str:
    """HTML-escape a value, returning empty string for None."""
    return _html.escape(str(value)) if value else ""


def _button(text: str | None, href: str | None, modifier: str = "positive") -> str:
    if not text:
        return ""
    url = _e(href) or "#"
    return f'<a href="{url}" class="p-button--{modifier}">{_e(text)}</a>'


def _render_hero(data: dict) -> str:
    title = _e(data.get("title"))
    subtitle = _e(data.get("subtitle"))
    body = _e(data.get("body"))
    cta = _button(data.get("cta_primary_text"), data.get("cta_primary_link"))

    subtitle_html = f'<p class="p-heading--4">{subtitle}</p>' if subtitle else ""
    body_html = f"<p>{body}</p>" if body else ""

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


def _render_basic_section(data: dict) -> str:
    title = _e(data.get("title"))
    body = _e(data.get("body"))
    items = data.get("list_items") or []

    body_html = f"<p>{body}</p>" if body else ""
    list_html = ""
    if items:
        lis = "\n          ".join(f"<li>{_e(i)}</li>" for i in items)
        list_html = f"<ul>\n          {lis}\n        </ul>"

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
        {list_html}
      </div>
    </div>
  </section>"""


def _render_cta_section(data: dict) -> str:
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


def _render_resources(data: dict) -> str:
    title = _e(data.get("title"))
    resources = data.get("resources") or []

    cards = []
    for r in resources:
        r_title = _e(r.get("title"))
        r_desc = _e(r.get("description"))
        r_link = r.get("link")
        r_link_text = _e(r.get("link_text") or "Learn more")
        link_html = (
            f'<a href="{_e(r_link)}">{r_link_text} &rsaquo;</a>' if r_link else ""
        )
        cards.append(
            f"""      <div class="col-3 col-medium-2">
        <div class="p-card">
          <div class="p-card__content">
            <h3 class="p-heading--5">{r_title}</h3>
            <p>{r_desc}</p>
            {link_html}
          </div>
        </div>
      </div>"""
        )

    cards_html = "\n".join(cards)

    return f"""  <section class="p-section">
    <div class="u-fixed-width">
      <hr class="p-rule" />
      <h2>{title}</h2>
    </div>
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
    data = section.get("data") or {}
    renderer = _RENDERERS.get(pattern, _render_basic_section)
    return renderer(data)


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
