# Project State

> **This file is maintained by AI agents and humans alike.**
> Every agent that makes changes to this project MUST update this file before finishing their session.
> Do not summarise changes anywhere else — the commit message belongs in git, the project state belongs here.

---

## Last updated

**2026-05-13** — New 3-step flow: parse → agent review (GLM-5.1 + Vanilla heuristics) → generate. Table-based copy doc parsing with pattern-specific extractors. Full pipeline end-to-end tested.

---

## What works

- `python app.py` starts the Flask server on port 8000
- **3-step UI flow**: Step 1 (parse copy doc), Step 2 (send to agent for review), Step 3 (generate & preview)
- **`/api/parse`** — fetches Google Docs via Docs API v1 with service account; parses both paragraph-based docs and table-based copy doc templates; returns structured sections with typed `data` dicts per pattern
- **`/api/review`** — sends parsed sections to GLM-5.1 via OpenRouter; system prompt includes full `vanilla-pattern-review.md` heuristics (H/C/R/V/P/W rules); returns pattern + variant + reasoning per section with heuristic citations
- **`/api/generate`** — renders sections into standalone HTML using VF 4.x Jinja macros; skips metadata sections; auto-detects page title from metadata
- `copycat/parser.py` — pattern-specific table extractors for metadata, hero, equal-heights-row, basic-section, resources, cta-section; also handles paragraph-based docs
- `copycat/mapper.py` — uses OpenRouter API (OpenAI-compatible) with GLM-5.1; `vanilla-pattern-review.md` embedded as system prompt; `load_dotenv(override=True)` ensures env vars take precedence
- `copycat/generator.py` — renders 6 patterns (hero, basic-section, cta-section, resources, equal-heights-row, metadata); metadata skipped during generation
- `templates/vf_wrappers/` — Jinja wrapper templates for hero, basic-section, cta-section, resources, equal-heights-row
- `templates/index.html` + `static/js/app.js` — 3-step UI with step indicator, VF-styled forms, collapsible debug panel
- Service account key at `.secrets/service-account.json`; configured via `GOOGLE_SERVICE_ACCOUNT_FILE` in `.env`
- **End-to-end tested** with MicroCloud copy doc (`?tab=t.jijjhiya0no5`): parse → review → generate produces 10K+ chars of valid VF HTML

---

## What's broken or incomplete

- **Images not rendered** — images detected as `[image:inlineObjectId]` or asset URLs; no download/inline rendering; asset URLs extracted but not used in rendered HTML
- **Pattern switch data mismatch** — when user changes a pattern dropdown, the `data` object stays from the original pattern; renderer uses what fields it finds
- **No test suite** — no unit or integration tests
- **No Jinja2 template output** — output is standalone HTML; cannot generate canonical.com-compatible Jinja2 templates
- **Generic table patterns** — patterns not in the known list (tiered list, text spotlight, data spotlight, etc.) use a generic fallback parser
- **Agent can suggest patterns outside render scope** — e.g., tiered list, divided section. The agent flags these as "outside preview scope" and falls back to basic-section, but user sees the suggestion

---

## What's in progress

Nothing.

---

## Next recommended action

1. Add renderers for more patterns (tiered list, text spotlight, data spotlight, logo section, etc.)
2. Add unit/integration tests for parser, mapper, and generator
3. Handle inline images — download from Google Docs API or render asset URLs as `<img>` tags
4. Allow user to edit section data (not just pattern dropdown) before generating

---

## Decisions already made (do not re-debate without strong reason)

| Decision | Choice | Where documented |
|---|---|---|
| Google Doc access | Docs API v1 with service account, no public sharing required | This file |
| Multi-tab docs | `?tab=` URL parameter, `includeTabsContent=true` API param | This file |
| Table-based copy docs | Pattern-specific parsers extract structured `data` dicts from "X pattern template" tables | This file |
| AI model | GLM-5.1 via OpenRouter API (OpenAI-compatible SDK) | This file |
| AI API key | `OPENROUTER_API_KEY` env var (falls back to `ANTHROPIC_API_KEY` for backward compat) | This file |
| 3-step flow | Parse (deterministic) → Agent review (AI) → Generate (deterministic render) | This file |
| Agent system prompt | Full `docs/vanilla-pattern-review.md` embedded as system prompt with H/C/R/V/P/W heuristics | This file |
| Skip AI when templates exist | If sections already have patterns from copy doc templates, they're used directly (no AI review needed) | This file |
| UI approach | Standalone Jinja2 + vanilla JS, no React build | `docs/CONVERSATION.md` §3 |
| Output format | Standalone HTML with VF CSS from CDN | `docs/CONVERSATION.md` §4 |
| VF macro rendering | Jinja2 env loads macros from `node_modules/vanilla-framework/templates`; wrapper templates handle `{% call %}` blocks | Previous STATE.md |
| VF CSS source | `assets.ubuntu.com` CDN (v4.51.0) | Previous STATE.md |
| VF npm package | Installed locally via `npm install vanilla-framework` | Previous STATE.md |
| Service account config | `GOOGLE_SERVICE_ACCOUNT_FILE` (file path, default `.secrets/service-account.json`) | This file |
| Debug output | UI shows collapsible `<details>` panels; browser console has `[copycat]` prefixed logs | This file |
| Metadata sections | Pattern "metadata" — extracted but not rendered; used for page title | This file |
| `load_dotenv` | Called with `override=True` to ensure `.env` values beat pre-existing env vars | This file |
