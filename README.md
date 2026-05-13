# Copycat

Turn a publicly-shared Google Doc into a [Vanilla Framework](https://vanillaframework.io/) web page using AI.

Paste a URL, review the AI's pattern suggestions, tweak if needed, and download a ready-to-deploy HTML file.

## Quick start

```bash
# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY

# Run
python app.py
# → http://localhost:8000
```

## How it works

1. **Paste** — Enter a Google Doc URL (must be shared as *Anyone with the link → Viewer*)
2. **Review** — The AI maps each heading section to a Vanilla Framework pattern. Override any suggestion via the dropdown.
3. **Preview & Download** — See the generated page in an iframe, then download the standalone HTML file.

## Patterns

| Pattern | When to use |
|---|---|
| `hero` | First section — main value proposition, tagline, CTA |
| `basic-section` | Content-heavy sections with paragraphs and lists (default fallback) |
| `cta-section` | Short sections focused on driving a single action |
| `resources` | Sections listing 3+ comparable items (cards grid) |

## Environment variables

| Variable | Required | Default | Description |
|---|---|---|---|
| `ANTHROPIC_API_KEY` | Yes | — | API key for the AI mapping step |
| `AI_MODEL` | No | `claude-sonnet-4-6` | Anthropic model identifier |
| `PORT` | No | `8000` | Dev server port |

## API

### `POST /api/parse`

Fetch, parse, and AI-map a Google Doc.

```json
{ "url": "https://docs.google.com/document/d/..." }
```

Returns an array of section mappings with `section_id`, `heading`, `pattern`, `reasoning`, and `data`.

### `POST /api/generate`

Render approved section mappings as a full HTML page.

```json
{ "page_title": "My Page", "sections": [ { "pattern": "hero", "data": { ... } } ] }
```

Returns `{ "html": "<!doctype html>..." }`.

## Known limitations

- Only **publicly-shared** Google Docs work (no OAuth)
- **Images** in the doc are not carried into the output
- Content **before the first heading** is silently dropped
- Changing a pattern dropdown does **not** re-map the section data — the renderer uses whatever fields it finds
- No test suite yet

## Project layout

```
app.py                 Flask routes
copycat/
  fetcher.py           Fetch Google Doc as HTML
  parser.py            Split HTML into sections by heading
  mapper.py            AI pattern mapping (Anthropic SDK)
  generator.py         Render sections as Vanilla Framework HTML
templates/index.html   3-step UI
static/js/app.js       Frontend wiring
```

## Adding a new pattern

1. Add a renderer in `copycat/generator.py` and register it in `_RENDERERS`
2. Update the knowledge base in `copycat/mapper.py:_KNOWLEDGE_BASE`
3. Add the pattern to the user prompt in `copycat/mapper.py:_USER_PROMPT_TEMPLATE`
4. Add it to the dropdown in `static/js/app.js:PATTERNS`
