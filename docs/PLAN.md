# Copycat — Build Plan

**Team:** 2 people  
**Time budget:** 6 hours  
**Goal:** Working demo: paste Google Doc URL → AI maps sections → user reviews → generated web page

---

## MVP scope

### In scope
- Public Google Docs only (shared as "Anyone with the link can view")
- 4 Vanilla Framework patterns: hero, basic-section, cta-section, resources
- Text content only (paragraphs, bullet lists, links) — no image extraction
- Client-side HTML download — no server-side file save
- Preview rendered in iframe

### Out of scope (explicitly deferred)
- Private/authenticated Google Docs (OAuth)
- Image extraction from Google Docs
- User editing the extracted text (pattern selection only, not content)
- Persistent storage / database
- Saving pages to canonical.com's template directory
- Test suite

---

## Status

### Done ✅
- [x] `copycat/fetcher.py` — Google Doc fetching via `?export=html`
- [x] `copycat/parser.py` — BeautifulSoup section extraction (H1/H2/H3 boundaries)
- [x] `copycat/mapper.py` — AI mapping with pattern knowledge base
- [x] `copycat/generator.py` — HTML rendering for all 4 patterns
- [x] `app.py` — Flask app with `/api/parse` and `/api/generate` routes
- [x] `templates/index.html` — 3-step UI shell
- [x] `static/js/app.js` — Vanilla JS wiring the 3 steps

### Next priorities (remaining 6h work)

#### High priority (needed for demo)
- [ ] **End-to-end test with a real Google Doc**
  - Create the demo doc (see "Demo doc" section below)
  - Run the full flow, verify the output looks good
  - Tune the AI prompt in `mapper.py` if pattern choices are wrong

- [ ] **Loading/error states polish**
  - The spinner and error messages are implemented but untested
  - Verify the "doc not public" error message is clear

- [ ] **Section card content preview**
  - Currently shows first paragraph + first 3 list items
  - Make sure truncation looks right for long content

#### Medium priority (improves demo quality)
- [ ] **Page title auto-detection**
  - `app.js` already pre-fills page title from the first hero heading
  - Test that this works correctly

- [ ] **Pattern change UX**
  - When user changes a dropdown, the content stays (AI-mapped data for original pattern)
  - Consider showing a tooltip: "Content was mapped for hero — some fields may be adapted"

- [ ] **Vanilla Framework version pin**
  - Currently uses `unpkg.com/vanilla-framework/build/vanilla.min.css` (latest)
  - Pin to a specific version for reproducibility

#### Stretch goals (only if time allows)
- [ ] **Image placeholder** — When the Google Doc has images, insert a grey placeholder `<img>` in the generated page
- [ ] **Re-map on pattern change** — Call the AI model again with just the changed section when the user switches pattern
- [ ] **Copy HTML button** — In addition to download, add a "Copy to clipboard" button

---

## Work split

### Person A — Backend / AI
| Time | Task |
|------|------|
| 0–0.5h | Install deps, verify `python app.py` starts |
| 0.5–1h | Test `fetcher.py` + `parser.py` with a real Google Doc |
| 1–2h | Test `mapper.py` — tune the AI prompt for better pattern choices |
| 2–3h | Test `generator.py` — verify rendered HTML looks correct in browser |
| 3–4h | Integration test: full flow end-to-end |
| 4–5h | Fix bugs found in integration testing |
| 5–6h | Polish, help prepare demo doc |

### Person B — Frontend / Integration
| Time | Task |
|------|------|
| 0–1h | Run the app, walk through the UI, identify UX gaps |
| 1–2h | Polish section review cards (content preview, badge styling) |
| 2–3h | Test the generate flow, verify iframe preview and download |
| 3–4h | Add any missing error states or loading feedback |
| 4–5h | Integration testing with Person A |
| 5–6h | Demo rehearsal, write the demo Google Doc |

---

## Demo doc structure

Create a Google Doc with this structure (share as "Anyone with the link can view"):

```
H1: Ubuntu for Enterprise
[Paragraph: Ubuntu is the world's most popular Linux distribution...]
[Paragraph: Trusted by leading companies worldwide.]

H2: Why Ubuntu?
[Bullet: Reliable — 5 years of LTS support]
[Bullet: Secure — built-in security features]
[Bullet: Open source — no vendor lock-in]
[Bullet: Scalable — from IoT to the cloud]

H2: Our products
[Paragraph: Choose the Ubuntu edition that fits your needs.]
[Bullet: Ubuntu Server — for cloud and data centre]
[Bullet: Ubuntu Desktop — for developers and enterprises]
[Bullet: Ubuntu Core — for IoT and embedded systems]

H2: Trusted by the world's leading companies
[Paragraph: From startups to Fortune 500, Ubuntu powers the world's infrastructure.]

H2: Get Ubuntu
[Paragraph: Download Ubuntu or speak to our team about enterprise support.]
[Link: Download Ubuntu → https://ubuntu.com/download]
[Link: Contact us → https://ubuntu.com/contact-us]
```

**Expected AI mappings:**
- "Ubuntu for Enterprise" → **hero**
- "Why Ubuntu?" → **basic-section** (bullet list of features)
- "Our products" → **resources** (3 comparable items)
- "Trusted by..." → **basic-section**
- "Get Ubuntu" → **cta-section** (links = primary action)

---

## Known issues / gotchas

1. **Content before first heading is dropped** — if the doc has text before any H1/H2/H3, the parser skips it. Start the doc with a heading.

2. **Google Docs wraps external links** in `https://www.google.com/url?q=...` redirect URLs. `parser.py` unwraps these, but if a link doesn't appear in the CTA buttons, check that it was detected correctly.

3. **AI JSON output** — `mapper.py` strips markdown code fences in case the model wraps the JSON. If you get a parse error, `print(raw)` in `mapper.py` before `json.loads(raw)` to see what the model actually returned.

4. **Vanilla Framework classes** — The renderer uses VF 4.x class names (`p-section--hero`, `p-cta-block`, `row--50-50`, etc.). If the page looks unstyled, check the CDN URL returns a valid CSS file.
