# Copycat — Project Genesis & Conversation Log

This document captures the full context behind this project: the original brief,
the design decisions made, the open questions that were resolved, and the reasoning
behind each architectural choice. Future agents and team members should read this
before making significant changes.

---

## Original brief

> Use agent intelligence to detect correct patterns for the sections inside a Google Doc and then
> create a one-to-one mapping between section and pattern. Using the selected patterns, create a
> webpage.

**Key constraints stated upfront:**
- Patterns = Jinja macros from [vanilla-framework](https://github.com/canonical/vanilla-framework/tree/main/templates/_macros)
- Knowledge base tells what pattern is good for what type of content
- 6 hours to build with a team of 2
- Good demo required at the end

**Open questions from the brief:**
1. What should the user interface be?
2. What should the parsed content of the Google Doc look like?
3. How will the codebase be structured?
4. What should the output look like?
5. What is achievable in 6 hours?
6. How can we have a good demo?

---

## Design decisions (with reasoning)

### 1. Google Doc access method

**Options considered:**
- A) Public export URL (`?export=html`) — no auth, doc must be publicly shared
- B) Google Docs API — full access including private docs, requires OAuth credentials
- C) User pastes text content — zero integration complexity

**Decision: Option A (public export URL)**

**Reasoning:**
- Zero credential setup for a 6-hour hackathon
- The export HTML is rich enough for BeautifulSoup to parse well
- Sufficient for the demo if the demo doc is pre-prepared and shared
- Unwrapping Google's redirect URLs (`google.com/url?q=...`) is handled in `parser.py`

**Trade-off:** Only works for publicly-shared docs.

---

### 2. Human-in-the-loop vs fully automatic

**Options considered:**
- A) Show AI's suggestions, let user change pattern per section before generating
- B) Fully automatic: URL in → page out, no review step

**Decision: Option A (human-in-the-loop with pattern review)**

**Reasoning:**
- Better demo story: shows the AI's reasoning explicitly
- Allows correction of wrong AI choices (AI is good but not perfect)
- The pattern dropdown is ~20 lines of JS — low cost for high demo value
- Gives the user a sense of control and transparency

**Trade-off:** ~1 extra hour of UI work.

---

### 3. UI approach: new minimal page vs extending the existing React app

**Context:** This project was initially conceived as an extension to `canonical/canonical.com`,
which has an existing page-generator feature built as a React/TypeScript SPA (`/create-page`).

**Options considered:**
- A) Extend the existing React app — consistent UI but requires TypeScript, build step
- B) New minimal Jinja2 + vanilla JS page — no build step, iterate instantly

**Decision: Standalone new Flask app with Jinja2 + vanilla JS**

**Reasoning:**
- The hackathon constraint (6 hours) makes build-step overhead costly
- The existing canonical.com React app has 5+ phases of complexity that would slow onboarding
- A standalone app is easier to demo independently
- Vanilla Framework CSS from CDN makes it look polished without custom styling
- The team can merge/integrate into canonical.com post-hackathon if desired

**Trade-off:** Creates a separate codebase rather than extending canonical.com.

---

### 4. Output format: Jinja2 macros vs standalone HTML

**Context:** Vanilla Framework provides Jinja2 macros (e.g., `vf_hero`, `vf_basic_section`)
that are used in canonical.com. The original brief mentioned these macros.

**Options considered:**
- A) Generate Jinja2 template code that calls VF macros (same as canonical.com does)
- B) Generate standalone HTML using Vanilla Framework CSS classes from CDN

**Decision: Option B (standalone HTML with VF CSS from CDN)**

**Reasoning:**
- Jinja2 macros require the canonical.com template environment to render — not portable
- Standalone HTML can be previewed in an iframe immediately and downloaded
- For the demo, seeing the rendered page is more impressive than seeing template code
- The VF CSS classes produce the same visual output as the macros

**Trade-off:** Output is not directly importable into canonical.com without adaptation.
Post-hackathon, `generator.py` could be extended to also output Jinja2 template code.

---

### 5. AI model choice

**Decision: `claude-sonnet-4-6` as the default (configurable via `AI_MODEL` env var)**

**Reasoning:**
- Fast enough for interactive use (target: < 10s for mapping)
- Structured JSON output is reliable with a clear prompt
- A mid-tier model is sufficient — the mapping task is not complex
- Swapping to a different model or provider only requires changing `AI_MODEL` and the SDK calls in `mapper.py`

---

### 6. Pattern knowledge base approach

**Decision:** Embed the knowledge base directly in the AI system prompt as structured text
(not a separate vector database or retrieval system).

**Reasoning:**
- 4 patterns fit easily in a short prompt — no retrieval needed
- Simpler architecture, no extra dependencies
- Easy to tune by editing `mapper.py:_KNOWLEDGE_BASE`

**Trade-off:** Doesn't scale if the number of patterns grows to 20+. For that, a vector store
or structured lookup would be needed.

---

## Codebase context: canonical.com page-generator

Before building Copycat, the team studied an existing non-production tool in canonical.com
(`/create-page`) that does a related job: a React form UI where users manually fill in content
to generate Jinja2 templates for canonical.com pages.

That system uses:
- JSON Schema + UI Schema pairs per pattern (dual-schema system)
- React frontend with TypeScript
- Flask backend with pattern classes (HeroSection, CTASection, etc.)
- djlint for template formatting

**Copycat is the "input side" complement** to that system: instead of a human filling in forms,
an AI model reads a Google Doc and fills in the content automatically.

**Key reference files in canonical.com:**
- `webapp/page_generator/__init__.py` — Pattern classes and HTML generation
- `static/json/page-generator/schemas/` — JSON Schema definitions per pattern
- `.claude/page-generator-architecture.md` — Full architecture reference

---

## Scope decisions for 6 hours

**What we explicitly cut:**
- Private/authenticated Google Docs (OAuth is a 2-hour rabbit hole)
- Image extraction (complex, low demo value)
- User editing text content (just pattern selection is enough for demo)
- Saving to canonical.com's template directory (out of scope for standalone app)
- Test suite (time constraint)

**What we kept that could have been cut:**
- Human-in-the-loop review step (kept because it's only 20 lines of JS and is core to the demo story)
- 4 patterns (could have done 2, but having all 4 makes the demo more realistic)

---

## Demo plan

**Preparation (before demo):**
1. Create a Google Doc with this structure and share it as "Anyone with the link can view":

```
H1: Ubuntu for Enterprise
  [2 short intro paragraphs]

H2: Why Ubuntu?
  [4-5 bullet points: Reliable, Secure, Open source, Scalable, Supported]

H2: Our products
  [Short intro paragraph]
  [3 bullets: Ubuntu Server, Ubuntu Desktop, Ubuntu Core — each with a description]

H2: Trusted by the world's leading companies
  [1-2 paragraphs about enterprise adoption]

H2: Get Ubuntu
  [1 short paragraph]
  [Link: Download Ubuntu → https://ubuntu.com/download]
  [Link: Contact us → https://ubuntu.com/contact-us]
```

**Expected AI output for this doc:**
- "Ubuntu for Enterprise" → **hero** (H1, intro copy)
- "Why Ubuntu?" → **basic-section** (bullet list)
- "Our products" → **resources** (3 discrete items)
- "Trusted by..." → **basic-section** (prose)
- "Get Ubuntu" → **cta-section** (link-heavy, short)

**Demo flow (live):**
1. Open `http://localhost:8000`
2. Paste the Google Doc URL
3. Click "Parse with AI" — show the loading state, then the 5 section cards with the AI's reasoning for each pattern choice
4. Point out that the AI correctly identified "Our products" as resources (card grid)
5. Show that you can change a pattern (e.g., change "Trusted by..." to resources to show it still works)
6. Click "Generate page"
7. Show the iframe preview — a real-looking Ubuntu-branded page
8. Click "Download HTML" to show it's a real standalone file

---

## Open questions (unresolved)

1. **Should the output be Jinja2 template code (for canonical.com integration) instead of or in addition to standalone HTML?**
   - Current: standalone HTML only
   - If yes: add a `generate_jinja_template()` function in `generator.py` mirroring the canonical.com page-generator's output format

2. **Post-hackathon: should this be merged into canonical.com or stay standalone?**
   - Current: standalone app
   - Merge path: add a `/doc-to-page` route to canonical.com, reuse the existing `PageGenerator` class, add Anthropic SDK to canonical.com's requirements

3. **Should the knowledge base be richer — e.g., include examples of good vs bad section content for each pattern?**
   - Current: brief description per pattern
   - Extension: add 2-3 good/bad examples per pattern to improve the AI's accuracy

4. **What happens to content before the first heading?**
   - Current: silently dropped (parser starts collecting at the first H1/H2/H3)
   - Fix: collect pre-heading text and treat it as a `body` field for a default hero section
