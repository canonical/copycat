import html as _html
from pathlib import Path
from jinja2 import Environment, FileSystemLoader

PATTERNS = {"hero", "basic-section", "cta-section", "resources", "equal-heights-row", "metadata"}

_VF_TEMPLATES_DIR = (
    Path(__file__).resolve().parent.parent
    / "node_modules"
    / "vanilla-framework"
    / "templates"
)

_WRAPPERS_DIR = Path(__file__).resolve().parent.parent / "templates" / "vf_wrappers"

_jinja_env = Environment(
    loader=FileSystemLoader([str(_WRAPPERS_DIR), str(_VF_TEMPLATES_DIR)]),
    autoescape=False,
    trim_blocks=True,
    lstrip_blocks=True,
)


def _e(value: str | None) -> str:
    return _html.escape(str(value)) if value else ""


def _render_wrapper(template_name: str, **kwargs) -> str:
    template = _jinja_env.get_template(template_name)
    return template.render(**kwargs)


def _render_hero(data: dict) -> str:
    blocks = []

    if data.get("body"):
        blocks.append(
            {
                "type": "description",
                "padding": "shallow",
                "item": {"type": "text", "content": data["body"]},
            }
        )

    cta_block = {}
    if data.get("cta_primary_text"):
        cta_block["primary"] = {
            "content_html": data["cta_primary_text"],
            "attrs": {"href": data.get("cta_primary_link") or "#"},
        }
    if data.get("cta_secondary_text"):
        cta_block.setdefault("secondaries", []).append(
            {
                "content_html": data["cta_secondary_text"],
                "attrs": {"href": data.get("cta_secondary_link") or "#"},
            }
        )
    if cta_block:
        blocks.append({"type": "cta-block", "padding": "shallow", "item": cta_block})

    return _render_wrapper(
        "hero.jinja",
        title_text=data.get("title", ""),
        subtitle_text=data.get("subtitle", ""),
        layout="50/50",
        is_split_on_medium=False,
        display_blank_signpost_image_space=False,
        blocks=blocks,
    )


def _render_equal_heights_row(data: dict) -> str:
    items_raw = data.get("items") or []

    items = []
    for i in items_raw:
        item = {
            "image_html": "",
            "title_text": i.get("title", ""),
            "description_html": _e(i.get("body", "")),
        }
        link_text = i.get("link_text")
        link_url = i.get("link_url")
        if link_text and link_url:
            item["cta_html"] = f'<a href="{_e(link_url)}">{_e(link_text)}</a>'
        items.append(item)

    return _render_wrapper(
        "equal-heights.jinja",
        title_text=data.get("title", ""),
        subtitle_text=data.get("body", ""),
        items=items,
        highlight_images=False,
        description_html="",
        cta_html="",
    )


def _render_basic_section(data: dict) -> str:
    items = []

    if data.get("body"):
        items.append(
            {
                "type": "description",
                "item": {"type": "text", "content": data["body"]},
            }
        )

    list_items_data = data.get("list_items") or []
    if list_items_data:
        list_items = [
            {"list_item_type": "tick", "content": _e(item)}
            for item in list_items_data
        ]
        items.append({"type": "list", "item": {"list_items": list_items}})

    if not items:
        items.append(
            {
                "type": "description",
                "item": {"type": "text", "content": ""},
            }
        )

    return _render_wrapper(
        "basic-section.jinja",
        title={"text": data.get("title", "")},
        label_text="",
        subtitle={},
        items=items,
        padding="default",
        is_split_on_medium=False,
        top_rule_variant="default",
        override_last_item_padding=False,
        attrs={},
    )


def _render_cta_section(data: dict) -> str:
    blocks = []

    if data.get("body"):
        blocks.append(
            {
                "type": "description",
                "item": {"type": "text", "content": data["body"]},
            }
        )

    cta_block = {}
    if data.get("cta_primary_text"):
        cta_block["primary"] = {
            "content_html": data["cta_primary_text"],
            "attrs": {"href": data.get("cta_primary_link") or "#"},
        }
    if data.get("cta_secondary_text"):
        cta_block.setdefault("secondaries", []).append(
            {
                "content_html": data["cta_secondary_text"],
                "attrs": {"href": data.get("cta_secondary_link") or "#"},
            }
        )
    if cta_block:
        blocks.append({"type": "cta", "item": cta_block})

    if not blocks:
        blocks.append(
            {"type": "cta", "item": {"type": "html", "content": ""}}
        )

    return _render_wrapper(
        "cta-section.jinja",
        title_text=data.get("title", ""),
        variant="block",
        layout="100",
        attrs={},
        blocks=blocks,
    )


def _render_resources(data: dict) -> str:
    resources_raw = data.get("resources") or []

    items = []
    for r in resources_raw:
        item = {
            "title": {"text": r.get("title", "")},
            "description": {"text": r.get("description", "")},
        }
        link = r.get("link")
        if link:
            item["title"]["link_attrs"] = {"href": link}
        items.append(item)

    category = {"title": data.get("title", ""), "items": items}

    blocks = [
        {
            "type": "resources",
            "render_images": False,
            "render_categories": True,
            "categories": [category],
        }
    ]

    return _render_wrapper(
        "resources.jinja",
        title={"text": data.get("title", "")},
        blocks=blocks,
        padding="default",
    )


_RENDERERS = {
    "hero": _render_hero,
    "basic-section": _render_basic_section,
    "cta-section": _render_cta_section,
    "resources": _render_resources,
    "equal-heights-row": _render_equal_heights_row,
}


def render_section(section: dict) -> str:
    pattern = section.get("pattern", "basic-section")
    data = section.get("data") or {}
    renderer = _RENDERERS.get(pattern, _render_basic_section)
    return renderer(data)


def generate_page(sections: list[dict], page_title: str = "Generated Page") -> str:
    renderable = [s for s in sections if s.get("pattern") != "metadata"]
    title_escaped = _e(page_title)
    body = "\n\n".join(render_section(s) for s in renderable)

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{title_escaped}</title>
  <link
    rel="stylesheet"
    href="https://assets.ubuntu.com/v1/vanilla_framework_version_4.51.0.min.css"
  />
</head>
<body>
  <main id="main-content">

{body}

  </main>
</body>
</html>
"""
