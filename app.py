import os
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/parse", methods=["POST"])
def api_parse():
    from copycat.fetcher import fetch_google_doc
    from copycat.parser import parse_sections
    from copycat.mapper import map_sections_to_patterns

    body = request.get_json(silent=True) or {}
    url = body.get("url", "").strip()
    if not url:
        return jsonify({"error": "URL is required"}), 400

    try:
        document = fetch_google_doc(url)
        sections, debug = parse_sections(document)
        if not sections:
            return jsonify(
                {
                    "error": (
                        "No sections found. "
                        "Make sure your Google Doc has H1/H2/H3 headings "
                        "or table-based pattern templates."
                    ),
                    "debug": debug,
                }
            ), 400
        has_template_patterns = any(
            s.get("pattern") and s["pattern"] not in ("", "basic-section")
            for s in sections
        )

        if has_template_patterns:
            mappings = []
            for s in sections:
                mappings.append({
                    "section_id": s["id"],
                    "heading": s["heading"],
                    "pattern": s["pattern"],
                    "reasoning": "From copy doc template",
                    "data": s.get("data") or {
                        "title": s["heading"],
                        "body": " ".join(s.get("paragraphs", [])),
                        "list_items": s.get("list_items", []),
                    },
                })
                if s.get("resources"):
                    mappings[-1]["data"]["resources"] = s["resources"]
                if s.get("metadata"):
                    mappings[-1]["data"]["metadata"] = s["metadata"]
        else:
            mappings = map_sections_to_patterns(sections)
        return jsonify({"sections": mappings, "debug": debug, "parsed_sections": sections})
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    except Exception as exc:
        app.logger.exception("Parse failed")
        return jsonify({"error": f"Unexpected error: {exc}"}), 500


@app.route("/api/generate", methods=["POST"])
def api_generate():
    from copycat.generator import generate_page

    body = request.get_json(silent=True) or {}
    sections = body.get("sections", [])
    page_title = body.get("page_title", "")

    if not page_title:
        for s in sections:
            meta = s.get("metadata") or (s.get("data", {}).get("metadata") if isinstance(s.get("data"), dict) else None)
            if meta and meta.get("title"):
                page_title = meta["title"]
                break
        if not page_title:
            page_title = "Generated Page"

    if not sections:
        return jsonify({"error": "No sections provided"}), 400

    try:
        page_html = generate_page(sections, page_title)
        return jsonify({"html": page_html})
    except Exception as exc:
        app.logger.exception("Generate failed")
        return jsonify({"error": f"Failed to generate page: {exc}"}), 500


if __name__ == "__main__":
    import logging

    logging.basicConfig(
        level=logging.DEBUG,
        format="%(asctime)s %(name)s %(levelname)s %(message)s",
    )
    port = int(os.environ.get("PORT", 8000))
    app.run(debug=True, port=port)
