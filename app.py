import os
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv

load_dotenv(override=True)

app = Flask(__name__)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/parse", methods=["POST"])
def api_parse():
    from copycat.fetcher import fetch_google_doc
    from copycat.parser import parse_sections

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
        return jsonify({"sections": sections, "debug": debug})
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    except Exception as exc:
        app.logger.exception("Parse failed")
        return jsonify({"error": f"Unexpected error: {exc}"}), 500


@app.route("/api/review", methods=["POST"])
def api_review():
    from copycat.mapper import review_sections

    body = request.get_json(silent=True) or {}
    sections = body.get("sections", [])
    if not sections:
        return jsonify({"error": "No sections provided for review"}), 400

    try:
        reviewed = review_sections(sections)
        return jsonify({"sections": reviewed})
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    except Exception as exc:
        app.logger.exception("Review failed")
        return jsonify({"error": f"Review failed: {exc}"}), 500


@app.route("/api/generate", methods=["POST"])
def api_generate():
    from copycat.generator import generate_page

    body = request.get_json(silent=True) or {}
    sections = body.get("sections", [])
    page_title = body.get("page_title", "")

    if not page_title:
        for s in sections:
            if s.get("pattern") == "metadata":
                meta = s.get("data", {}).get("metadata") or s.get("metadata")
                if meta and meta.get("title"):
                    page_title = meta["title"]
                    break
            elif s.get("data", {}).get("title"):
                page_title = s["data"]["title"]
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
