# Copycat

Turn a Google Doc copy doc into a [Vanilla Framework](https://vanillaframework.io/) web page using AI.

Paste a URL, review the AI's pattern suggestions, tweak if needed, and download a ready-to-deploy HTML file.

## Quick start

```bash
# Create and activate a virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Install Vanilla Framework (for Jinja macros)
npm install

# Configure environment
cp .env.example .env
# Edit .env — add your OPENROUTER_API_KEY and GOOGLE_SERVICE_ACCOUNT_FILE

# Run
python app.py
# → http://localhost:8000
```

## How it works

1. **Parse** — Enter a Google Doc URL. The doc is fetched via the Docs API and parsed into sections.
2. **Agent review** — Send the parsed sections to the AI agent (GLM-5.1). It reviews each section against Vanilla Framework heuristics, assigns a pattern and variant, and flags issues with heuristic IDs.
3. **Generate** — Render the approved sections into a standalone HTML page with Vanilla Framework CSS, preview it, and download.

## Prerequisites

- A Google Cloud service account with Docs API access (key file in `.secrets/`)
- The doc must be shared with the service account email
- An [OpenRouter](https://openrouter.ai/) API key for the AI review step

## Environment variables

| Variable | Required | Default | Description |
|---|---|---|---|
| `OPENROUTER_API_KEY` | Yes | — | OpenRouter API key for AI review |
| `AI_MODEL` | No | `z-ai/glm-5.1` | Model identifier passed to OpenRouter |
| `GOOGLE_SERVICE_ACCOUNT_FILE` | Yes | `.secrets/service-account.json` | Path to service account JSON key |
| `PORT` | No | `8000` | Dev server port |

## API

### `POST /api/parse`

Fetch and parse a Google Doc (no AI). Returns structured sections.

```json
{ "url": "https://docs.google.com/document/d/.../edit?tab=..." }
```

### `POST /api/review`

AI review of parsed sections. Returns pattern + variant + reasoning per section.

```json
{ "sections": [ { "id": "section_hero", "pattern": "hero", "data": { ... } } ] }
```

### `POST /api/generate`

Render reviewed sections as a full HTML page.

```json
{ "page_title": "My Page", "sections": [ { "pattern": "hero", "data": { ... } } ] }
```

Returns `{ "html": "<!doctype html>..." }`.

## Patterns

| Pattern | When to use |
|---|---|
| `hero` | First section — main value proposition, tagline, CTA |
| `basic-section` | Content-heavy sections with paragraphs and lists (default fallback) |
| `cta-section` | Short sections focused on driving a single action |
| `resources` | Sections listing 3+ comparable items (cards grid) |
| `equal-heights-row` | Parallel items with subheadings, descriptions, and links |
| `metadata` | Page metadata — not rendered, used for title/URL |

## Known limitations

- Only Google Docs shared with the service account work (no public-link fetching)
- **Images** are detected but not rendered in the output
- Changing a pattern dropdown does **not** re-map the section data
- No test suite yet

## Project layout

```
app.py                 Flask routes (3 API endpoints)
copycat/
  fetcher.py           Fetch doc via Google Docs API (service account + tab support)
  parser.py            Parse into sections (paragraph-based or table-based copy docs)
  mapper.py            AI review via OpenRouter + Vanilla heuristics
  generator.py         Render sections as VF HTML via Jinja macros
templates/index.html   3-step UI
static/js/app.js       Frontend wiring
docs/
  STATE.md             Current project state (kept up to date)
  vanilla-pattern-review.md  Heuristic rules for the AI agent
```
