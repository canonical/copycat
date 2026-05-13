# Project State

> **This file is maintained by AI agents and humans alike.**
> Every agent that makes changes to this project MUST update this file before finishing their session.
> Do not summarise changes anywhere else — the commit message belongs in git, the project state belongs here.

---

## Last updated

**2026-05-13** — Connected vanilla-pattern-review.md to mapper; richer pattern output with heuristics, variants, issues.

---

## What works

- `python app.py` starts the Flask server on port 8000
- `copycat/fetcher.py` — converts a Google Doc URL to its export URL and fetches HTML
- `copycat/parser.py` — splits exported HTML into sections on H1/H2/H3 boundaries; unwraps Google redirect links
- `copycat/mapper.py` — sends parsed sections to the AI model using `docs/vanilla-pattern-review.md` as the system prompt; returns richer JSON including `ideal_pattern`, `variant`, `heuristics`, `issues` per section
- `copycat/generator.py` — renders all 4 patterns (hero, basic-section, cta-section, resources) as Vanilla Framework HTML
- `templates/index.html` + `static/js/app.js` — 3-step UI: URL input → section review cards with pattern dropdowns → iframe preview + download

---

## What's broken or incomplete

- **Not end-to-end tested** — the full pipeline (URL → parsed sections → AI mapping → generated HTML) has not been run against a real Google Doc
- **Hero right column is empty** — `row--50-50` leaves a blank right half because images are not supported; once image extraction is added the right col should receive it
- **Images not supported** — images in the Google Doc are silently ignored; no placeholder is inserted in the generated page
- **Pre-heading content dropped** — text appearing before the first H1/H2/H3 in the doc is not collected; the parser starts at the first heading
- **Pattern switch data mismatch** — when the user changes a pattern dropdown, the `data` object remains what the AI generated for the original pattern; the new pattern renderer just uses what fields it finds, which usually works but can produce thin output
- **Variant not rendered** — the AI now recommends a `variant` per section (e.g. "50/50", "full-width") but `generator.py` does not yet implement variant-specific HTML; all patterns render their default layout
- **No test suite** — no unit or integration tests exist
- **No Jinja2 output option** — output is standalone HTML only; cannot generate canonical.com-compatible Jinja2 templates

---

## What's in progress

Nothing — fresh scaffold, no in-progress work.

---

## Next recommended action

**First session priority:** end-to-end smoke test.

1. Copy `.env.example` to `.env` and add your `ANTHROPIC_API_KEY`
2. `pip install -r requirements.txt && python app.py`
3. Create the demo Google Doc (structure is in `docs/PLAN.md` → "Demo doc structure") and share it as "Anyone with the link can view"
4. Paste the URL into the app and run the full flow
5. If the AI's pattern choices are wrong, edit the knowledge base in `mapper.py:_KNOWLEDGE_BASE` and re-test
6. Update this file with the results

---

## Decisions already made (do not re-debate without strong reason)

| Decision | Choice | Where documented |
|---|---|---|
| Google Doc access | Public export URL (`?export=html`), no auth | `docs/CONVERSATION.md` §1 |
| UI approach | Standalone Jinja2 + vanilla JS, no React build | `docs/CONVERSATION.md` §3 |
| Output format | Standalone HTML with VF CSS from CDN | `docs/CONVERSATION.md` §4 |
| AI provider | Anthropic SDK, model via `AI_MODEL` env var | `docs/CONVERSATION.md` §5 |
| Knowledge base storage | Embedded in system prompt (not a vector DB) | `docs/CONVERSATION.md` §6 |
| Human-in-loop | Yes — user reviews pattern choices before generating | `docs/CONVERSATION.md` §2 |
