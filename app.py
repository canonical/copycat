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
        raw_html = fetch_google_doc(url)
        sections = parse_sections(raw_html)
        if not sections:
            return jsonify(
                {
                    "error": (
                        "No sections found. "
                        "Make sure your Google Doc has H1/H2/H3 headings."
                    )
                }
            ), 400
        mappings = map_sections_to_patterns(sections)
        return jsonify({"sections": mappings})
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
    page_title = body.get("page_title", "Generated Page")

    if not sections:
        return jsonify({"error": "No sections provided"}), 400

    try:
        page_html = generate_page(sections, page_title)
        return jsonify({"html": page_html})
    except Exception as exc:
        app.logger.exception("Generate failed")
        return jsonify({"error": f"Failed to generate page: {exc}"}), 500


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    app.run(debug=True, port=port)
