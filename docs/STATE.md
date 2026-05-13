# Project State

> **This file is maintained by AI agents and humans alike.**
> Every agent that makes changes to this project MUST update this file before finishing their session.
> Do not summarise changes anywhere else — the commit message belongs in git, the project state belongs here.

---

## Last updated

**2026-05-13** — Added table-based copy doc template parsing; parser now extracts structured data from "X pattern template" tables; added equal-heights-row renderer; supports both paragraph-based and table-based Google Docs.

---

## What works

- `python app.py` starts the Flask server on port 8000 (with `DEBUG` level logging to console)
- `copycat/fetcher.py` — fetches Google Docs via the **Docs API v1** using a **service account**; supports `?tab=` URL parameter for multi-tab docs; uses raw HTTP `?includeTabsContent=true` for tabs support
- `copycat/parser.py` — parses both:
  - **Paragraph-based docs**: sections split on H1/H2/H3 boundaries with paragraphs, list items, links
  - **Table-based copy doc templates**: tables with "X pattern template" in the first cell are parsed with pattern-specific extractors (metadata, hero, equal-heights-row, basic-section, resources, cta-section); returns structured `data` dicts with typed fields per pattern
- `copycat/mapper.py` — sends parsed sections to the AI model; if sections already have patterns from copy doc templates, AI mapping is skipped; knowledge base updated for VF 4.x block-based API including equal-heights-row and metadata patterns
- `copycat/generator.py` — renders 6 patterns (hero, basic-section, cta-section, resources, equal-heights-row, metadata) using **VF Jinja macros**; metadata sections are skipped during generation; outputs standalone HTML with VF CSS from `assets.ubuntu.com` CDN
- `templates/index.html` + `static/js/app.js` — 3-step UI styled with VF 4.x; supports all 6 pattern dropdowns; auto-populates page title from metadata section; debug panels show parsed JSON
- Wrapper Jinja templates in `templates/vf_wrappers/` for hero, basic-section, cta-section, resources, equal-heights-row
- **End-to-end tested** with the MicroCloud copy doc (`?tab=t.jijjhiya0no5`): fetch → parse → generate produces 10K+ chars of valid VF HTML
- Service account key at `.secrets/service-account.json`; configured via `GOOGLE_SERVICE_ACCOUNT_FILE` in `.env`

---

## What's broken or incomplete

- **AI mapping requires valid ANTHROPIC_API_KEY** — the AI mapper is not tested end-to-end because the API key is invalid; copy doc templates bypass AI mapping so generation still works
- **Images not rendered** — images are detected as `[image:inlineObjectId]` or asset URLs; no download/inline rendering; asset URLs from `—-> [Asset link]` markers are extracted but not rendered
- **Pattern switch data mismatch** — when the user changes a pattern dropdown, the `data` object remains from the original pattern; the new pattern renderer uses what fields it finds
- **No test suite** — no unit or integration tests exist
- **No Jinja2 template output** — output is standalone HTML; cannot generate canonical.com-compatible Jinja2 templates
- **Generic table patterns** — table patterns not in the known list (tiered list, text spotlight, data spotlight, etc.) use a generic fallback parser that may not extract content optimally
- **Equal heights duplicate in some docs** — the equal-heights-row parser may produce duplicate content if the table structure differs from the expected layout

---

## What's in progress

Nothing.

---

## Next recommended action

1. Fix the ANTHROPIC_API_KEY to test AI mapping for paragraph-based docs (docs without pattern templates)
2. Add renderers for more patterns (tiered list, text spotlight, data spotlight, etc.)
3. Add unit/integration tests for parser and generator
4. Handle inline images — download from Google Docs API or render asset URLs

---

## Decisions already made (do not re-debate without strong reason)

| Decision | Choice | Where documented |
|---|---|---|
| Google Doc access | Docs API v1 with service account, no public sharing required | This file |
| Multi-tab docs | `?tab=` URL parameter, `includeTabsContent=true` API param | This file |
| Table-based copy docs | Pattern-specific parsers extract structured `data` dicts from "X pattern template" tables | This file |
| Skip AI when templates exist | If any section has a non-basic pattern from the template, use template patterns directly | This file |
| UI approach | Standalone Jinja2 + vanilla JS, no React build | `docs/CONVERSATION.md` §3 |
| Output format | Standalone HTML with VF CSS from CDN | `docs/CONVERSATION.md` §4 |
| AI provider | Anthropic SDK, model via `AI_MODEL` env var | `docs/CONVERSATION.md` §5 |
| Knowledge base storage | Embedded in system prompt (not a vector DB) | `docs/CONVERSATION.md` §6 |
| Human-in-loop | Yes — user reviews pattern choices before generating | `docs/CONVERSATION.md` §2 |
| VF macro rendering | Jinja2 env loads macros from `node_modules/vanilla-framework/templates`; wrapper templates handle `{% call %}` blocks | Previous STATE.md |
| VF CSS source | `assets.ubuntu.com` CDN (v4.51.0) | Previous STATE.md |
| VF npm package | Installed locally via `npm install vanilla-framework` | Previous STATE.md |
| Service account config | `GOOGLE_SERVICE_ACCOUNT_FILE` (file path, default `.secrets/service-account.json`) | This file |
| Debug output | UI shows collapsible `<details>` panels with parsed JSON and raw elements; browser console has `[copycat]` prefixed logs | This file |
| Metadata sections | Pattern "metadata" — extracted but not rendered on the page; used for page title | This file |
