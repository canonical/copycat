# Copycat — Agent Instructions

> **What this project is:** A standalone Flask web app that turns a publicly-shared Google Doc
> into a Vanilla Framework web page. A user pastes a Google Doc URL, an AI model maps each
> heading section to a design pattern, the user reviews/overrides the mappings, and the app
> generates a complete HTML page using Vanilla Framework CSS.

---

## Agent responsibility: keep STATE.md current

**You must update `docs/STATE.md` after every work session — no exceptions.**

`docs/STATE.md` is the single source of truth about where the project stands right now.
The next agent (or person) who picks up this project will read it first. If it is stale,
they will waste time re-discovering things you already know.

After every session, update these sections in `docs/STATE.md`:
- **Last updated** — today's date and a one-line summary of what changed
- **What works** — features that are complete and manually verified
- **What's broken or incomplete** — known bugs, gaps, or half-finished work
- **What's in progress** — work started but not yet complete
- **Next recommended action** — the single most important thing the next agent should do

Do not summarise your changes anywhere else. The commit message goes in git.
The state of the project goes in `docs/STATE.md`.

---

## Running the app

```bash
# Install deps
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env:
#   ANTHROPIC_API_KEY — your API key (currently uses Anthropic; see "Swapping AI providers")
#   AI_MODEL          — which model to use (default: claude-sonnet-4-6)
#   PORT              — port for the dev server (default: 8000)

# Start
python app.py
# → http://localhost:8000
```

---

## Project layout

```
copycat/
├── app.py                   Flask app — all routes
├── requirements.txt
├── .env.example
│
├── copycat/                 Core Python package
│   ├── fetcher.py           Fetch Google Doc HTML via ?export=html
│   ├── parser.py            Split HTML into sections by H1/H2/H3 headings
│   ├── mapper.py            Call AI model → JSON pattern mappings
│   └── generator.py         Render pattern mappings as Vanilla Framework HTML
│
├── templates/
│   └── index.html           3-step UI: URL input → review → preview
│
├── static/
│   └── js/app.js            Vanilla JS — wires the 3-step UI to the API
│
└── docs/
    ├── STATE.md             ← LIVING DOCUMENT — current project state (keep updated)
    ├── PLAN.md              Build plan, work split, demo doc structure
    └── CONVERSATION.md     Full design context, decisions, and reasoning
```

---

## Architecture

### End-to-end flow

```
User pastes Google Doc URL
        │
        ▼
POST /api/parse
  1. fetcher.fetch_google_doc(url)
     - Extracts doc ID from URL with regex
     - Fetches https://docs.google.com/document/d/{id}/export?format=html
     - Returns raw HTML string

  2. parser.parse_sections(html)
     - BeautifulSoup splits HTML on H1/H2/H3 tag boundaries
     - Each section: { id, heading, heading_level, paragraphs[], list_items[], links[] }

  3. mapper.map_sections_to_patterns(sections)
     - Sends all sections as JSON to the configured AI model (AI_MODEL env var)
     - System prompt contains a knowledge base: which pattern fits which content type
     - AI returns a JSON array: one mapping per section
     - Each mapping: { section_id, heading, pattern, reasoning, data }

  Returns: { sections: [...mappings] }
        │
        ▼ (user reviews and optionally changes pattern dropdowns)
        │
POST /api/generate
  4. generator.generate_page(sections, page_title)
     - Iterates over approved section mappings
     - Calls pattern-specific renderer for each section
     - Wraps in full HTML page with Vanilla Framework CSS from CDN
     - Returns complete HTML string as { html: "..." }
        │
        ▼
Browser renders page in <iframe srcdoc="...">
User can download the HTML file
```

---

## Patterns (Vanilla Framework)

The app supports 4 patterns. Each has a renderer in `generator.py` and matching rules in
`mapper.py:_KNOWLEDGE_BASE`. The AI uses the knowledge base to decide which pattern fits
each section.

### hero
**When to use:** First section of the page (H1), main value proposition, tagline.

**Data fields:**
```json
{
  "title": "Ubuntu for Enterprise",
  "subtitle": "The world's #1 open source OS",
  "body": "Optional short description",
  "cta_primary_text": "Get Ubuntu",
  "cta_primary_link": "https://ubuntu.com/download"
}
```

**Generated HTML:** `<section class="p-section--hero">` with `row--50-50`.

---

### basic-section
**When to use:** Content-heavy sections — paragraphs, bullet lists, feature descriptions.
Default choice when nothing else fits better.

**Data fields:**
```json
{
  "title": "Why Ubuntu?",
  "body": "A paragraph of text",
  "list_items": ["Reliable", "Secure", "Open source"]
}
```

**Generated HTML:** `<section class="p-section">` with `row--50-50`, `<hr class="p-rule">`,
title left / body+list right.

---

### cta-section
**When to use:** Short sections focused on driving one user action. Minimal text, one clear button.

**Data fields:**
```json
{
  "title": "Ready to get started?",
  "body": "Optional short description",
  "cta_primary_text": "Download now",
  "cta_primary_link": "https://ubuntu.com/download",
  "cta_secondary_text": "Contact us",
  "cta_secondary_link": "https://ubuntu.com/contact"
}
```

**Generated HTML:** `<section class="p-section">` with `u-fixed-width` and `p-cta-block`.

---

### resources
**When to use:** Sections listing 3+ comparable items — products, use cases, features.
Content fits a card grid.

**Data fields:**
```json
{
  "title": "Our products",
  "resources": [
    {
      "title": "Ubuntu Server",
      "description": "The most popular Linux for cloud deployments",
      "link": "https://ubuntu.com/server",
      "link_text": "Learn more"
    }
  ]
}
```

**Generated HTML:** `<section class="p-section">` with `u-fixed-width` header + `row` of
`col-3` `p-card` elements.

---

## API reference

### `GET /`
Returns the main UI page (`templates/index.html`).

### `POST /api/parse`
**Request:**
```json
{ "url": "https://docs.google.com/document/d/..." }
```

**Success (200):**
```json
{
  "sections": [
    {
      "section_id": "section_0",
      "heading": "Ubuntu for Enterprise",
      "pattern": "hero",
      "reasoning": "H1 heading with intro text — ideal hero content",
      "data": { "title": "Ubuntu for Enterprise", "subtitle": "..." }
    }
  ]
}
```

**Error (400/500):**
```json
{ "error": "Human-readable error message" }
```

### `POST /api/generate`
**Request:**
```json
{
  "page_title": "Ubuntu for Enterprise",
  "sections": [
    { "pattern": "hero", "data": { "title": "...", "subtitle": "..." } }
  ]
}
```

**Success (200):**
```json
{ "html": "<!doctype html>..." }
```

---

## How to add a new pattern

1. **Add a renderer** in `generator.py`:
   ```python
   def _render_my_pattern(data: dict) -> str:
       return f'<section class="p-section">...</section>'
   ```
   Register it in `_RENDERERS`:
   ```python
   _RENDERERS = { ..., "my-pattern": _render_my_pattern }
   ```

2. **Update the knowledge base** in `mapper.py:_KNOWLEDGE_BASE` — describe when to use it.

3. **Update the user prompt** in `mapper.py:_USER_PROMPT_TEMPLATE` — add it to the `pattern`
   enum and define its `data` schema.

4. **Add to the UI dropdown** in `static/js/app.js:PATTERNS`:
   ```js
   { value: "my-pattern", label: "My Pattern" },
   ```

---

## Swapping AI providers

The AI mapping step lives entirely in `copycat/mapper.py`. It currently uses the Anthropic SDK.
To use a different provider:

1. Replace the Anthropic SDK calls in `mapper.py` with your provider's SDK.
2. The rest of the codebase is provider-agnostic — `fetcher.py`, `parser.py`, and
   `generator.py` have no AI dependencies.
3. The prompts (`_SYSTEM_PROMPT`, `_USER_PROMPT_TEMPLATE`) are plain text and work with any
   instruction-following model.
4. The model is configurable without touching code via the `AI_MODEL` env var (read in
   `mapper.py:map_sections_to_patterns`).

---

## Environment variables

| Variable | Required | Default | Description |
|---|---|---|---|
| `ANTHROPIC_API_KEY` | Yes | — | API key for the AI provider |
| `AI_MODEL` | No | `claude-sonnet-4-6` | Model identifier passed to the AI client |
| `PORT` | No | `8000` | Port for the Flask dev server |

---

## What is implemented

- [x] Google Doc fetching (`fetcher.py`)
- [x] Section parsing from HTML (`parser.py`)
- [x] AI pattern mapping with configurable model (`mapper.py`)
- [x] HTML generation for all 4 patterns (`generator.py`)
- [x] Flask routes (`app.py`)
- [x] 3-step UI (`templates/index.html` + `static/js/app.js`)

## Known gaps (do NOT implement without updating STATE.md)

- [ ] Image extraction — images in the Google Doc are not carried into the generated page
- [ ] Private docs — only publicly-shared docs work; no OAuth flow
- [ ] Content before the first heading is silently dropped
- [ ] No test suite
- [ ] Generated output is standalone HTML; no Jinja2 template output option

---

## Common failure modes

| Error | Cause | Fix |
|---|---|---|
| `Document is not publicly accessible` | Doc sharing is restricted | Share → "Anyone with the link" → Viewer |
| `ANTHROPIC_API_KEY is not set` | Missing env var | Add to `.env` |
| `No sections found` | Doc has no H1/H2/H3 headings | Add headings: Format → Paragraph styles → Heading 1/2/3 |
| AI returns non-JSON | Model output included prose or fences | `mapper.py` strips fences; if still failing, print `raw` before `json.loads` |
| Page looks unstyled | CDN URL for Vanilla Framework CSS is wrong or blocked | Check `<link>` tag in `generator.py:generate_page` |

---

## Vanilla Framework CSS

The UI and generated pages both load Vanilla Framework from the unpkg CDN:
```
https://unpkg.com/vanilla-framework/build/vanilla.min.css
```

VF docs: https://vanillaframework.io/docs
