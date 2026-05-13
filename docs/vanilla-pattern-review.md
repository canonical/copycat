# Vanilla pattern review — instructions

Review a PM copy doc section by section against Canonical's Vanilla design system. For each section: (1) check whether the declared pattern's slots and limits accommodate the content, (2) check whether a different pattern or variant fits better, (3) after all sections are processed, check page-level composition.

**Source authority.** Rules are grounded in Canonical's internal Vanilla pattern docs. Where the PM template's character limits differ from the design system's, the design system is authoritative for layout integrity and the PM template is authoritative for content guidance.

**General rules:**

1. Don't cut content to fit a pattern. When content exceeds limits, suggest a different pattern. Reducing copy is the PM's call.
2. Basic section is the authoritative fallback. If the PM chose Basic section and the content fits, don't suggest changes unless composition demands it.
3. Cite the heuristic ID (H/C/R/V/P/W-###) when suggesting any change.
4. Variant before pattern. If a variant change solves the problem, prefer it over switching patterns.
5. Never suggest the 75/25 hero variant — deprecated.
6. Hero is fixed. Don't suggest moving, removing, or duplicating it.
7. If a section is fine, say so explicitly. PMs need confirmation, not just exceptions.
8. Images should be linked from the asset manager. Flag if not.

---

## Application workflow

1. Parse the PM doc section by section, reading the declared pattern label and content.
2. Run hard rules (H-###) first. Structural; if they fail, halt and report.
3. For each section, look up the pattern below for slots, limits, and variants.
4. Run content-fit heuristics (C-###) against the section's content.
5. Run replacement heuristics (R-###) to check whether the design system's "When NOT to use" applies. Note that R-006 and R-008 are mirrors — they should not both fire on the same section; check which direction applies.
6. Run variant heuristics (V-###) to recommend the best variant of either the original or the suggested pattern.
7. After all sections are processed, run composition heuristics (P-###) across the page as a whole.
8. Run pitfall heuristics (W-###) as a safety net for known PM mistakes.
9. For each suggestion, cite the heuristic ID and explain in 1–2 sentences why the change is being proposed.
10. If a section is fine, say so explicitly.

Heuristic categories:

- **H-### Hard rules** — Design-system-enforced. Non-negotiable.
- **C-### Content fit** — Does the content fit the pattern's slots?
- **R-### Replacement** — When the design system says "use pattern X instead."
- **V-### Variant** — Is there a better variant of the same pattern?
- **P-### Composition** — Does the pattern fit the page's rhythm?
- **W-### Pitfall** — Common PM mistakes.

---

## Pattern reference

### Pattern: Hero

- **Vanilla docs:** https://vanillaframework.io/docs/patterns/hero
- **PM template label:** `HERO`
- **Purpose:** Prominent banner at the top of the page communicating the core value proposition.
- **Hard rules:** Mandatory first section. Only one per page. See H-001.

| Slot | Required | Limit | Notes |
|---|---|---|---|
| Heading | Yes | 60ch | H1. Ideally one line, up to two. |
| Subheading | No | 60ch | Aim for one line. |
| Body | No | 300ch | Supporting description. |
| CTA block | No | — | See CTA block. |
| Image | Depends | — | Required for 50/50 variant. |
| Signpost image | No | — | Small logo/wordmark; signpost variant only. |

CTA character limits inside Hero follow CTA block rules (H-005). If a link ends with `>`, replace with `›`.

**Variants:**

- **full-width (default)** — 50/50 split content, cinematic image at the bottom. Use when the image carries narrative weight.
- **50/50** — Content right, 3:2 or 16:9 image left. Image required.
- **signpost** — Small logo/wordmark beside hero content. Use for product/partner identity.
- **fallback** — Title and subtitle in their own row above the rest. Use when body is long and hard to balance with an image.
- **75/25 — DEPRECATED.** Never recommend. See H-002.

---

### Pattern: Equal heights

- **Vanilla docs:** https://vanillaframework.io/docs/patterns/equal-heights
- **PM template label:** `EQUAL HEIGHTS ROW`
- **Purpose:** Horizontal row of equal-height blocks. For parallel items: features, benefits, product options, key resources.
- **Best practice:** Keep content volume similar across columns.
- **Minimum:** 3 columns recommended.

| Slot | Required | Limit | Notes |
|---|---|---|---|
| Heading | Yes | 70ch | 4-column width; H2. |
| Subheading | No | 100ch | 2-column width; H5. |
| Body | No | ~300ch (PM template) | Introductory context. |
| Equal height blocks | Yes | — | Per-item: 100ch subheading + 180ch paragraph + 60ch CTA. May contain heading, body, image, list, and/or CTA block. |
| Image | No | — | |
| CTA block | No | — | Section-level. |

**Variants:**

- **full-width (default)** — Blocks span full content width.
- **full-width with predefined image ratio** — Image ratios constrained for visual consistency.
- **50/50** — Heading left, blocks and body right.
- **25/75** — Narrow heading column left, blocks and body right.

**When NOT to use (design system):**

- Items need rich/varied content per item → **Divided section** (R-001).
- Single topic with supporting material → **Basic section** (R-003).
- Paired titles + descriptions in a text-heavy list → **Tiered list** (R-002).

---

### Pattern: Basic section

- **Vanilla docs:** https://vanillaframework.io/docs/patterns/basic-section
- **PM template label:** `BASIC SECTION`
- **Purpose:** Two-column layout for a single topic with a mix of content blocks. Flexible, general-purpose.
- **Best practice:** ≤7 content blocks. Avoid mixing unrelated messages.
- **Authoritative fallback.** Use when unsure.

| Slot | Required | Limit | Notes |
|---|---|---|---|
| Heading | Yes | 60ch | 4-column width; H2. |
| Eyebrow | No | 30ch | Optional muted label above the title. |
| Subheading | No | h4: 100ch / h5: 300ch | Hierarchy beneath the title. |
| Body | No | 600ch | Long-form description. |
| Content area | Yes | — | Accepts the blocks below. |

**Supported content blocks:** Subtitle/subheading, description/body, Image, Video (16:9), List, Code block, Logo block, Linked logo block, CTA block, Notification.

**Variants:**

- **50/50 (medium)** — Title left, content area right.
- **full-width (medium)** — Content stacks vertically.
- **Small screens** — Always stacks.

**When NOT to use (design system):**

- Multiple topics need separation → **Tiered list**, **Equal heights**, or **Divided section**.
- Content needs to be scanned like a list → as above.
- One content block is sufficient and dedicated → use the dedicated pattern (Logo section, Linked logo section, Resources). See R-004.
- Immersive/highlight-oriented layout fits better → **Rich vertical list**, **Text spotlight**, or **Data spotlight**.

---

### Pattern: Resources

- **Vanilla docs:** https://vanillaframework.io/docs/patterns/resources
- **PM template label:** `RESOURCES`
- **Purpose:** Curated collection at a glance. Each resource: title + optional image, description, author(s), date. 1–5 categories, each with 1–5 items.
- **Typical position:** Near the bottom of the page.

| Slot | Required | Limit | Notes |
|---|---|---|---|
| Heading | Yes | 60ch | 4-column width; H2. |
| Body | No | 600ch | Introductory context. |
| CTA block | No | — | Optional section-level CTA. |
| Category | No | 60ch heading; 1–5 per section | H3. |
| Article block | Yes | 1–5 per category | The individual resource unit. |

**Variants:**

- **With categories** — Grouped under labeled categories. Use for mixed types.
- **Without categories** — Ungrouped list. Use when all items are the same type.
- **Mixed image types** — Article blocks may use thumbnails, partner logos, or no image. Don't mix arbitrarily within one category.

**Blog handling:** Supports static and API-fetched blog posts. Imported descriptions truncate after 180ch. For custom framing, supply a static description.

**When NOT to use (design system):**

- Limited to recent blog posts only → **Blog** pattern (R-005).

---

### Pattern: CTA section

- **Vanilla docs:** https://vanillaframework.io/docs/patterns/cta-section
- **PM template labels:** `CALL TO ACTION WITH LINK`, `CALL TO ACTION WITH BUTTONS`
- **Purpose:** Prominent section encouraging a single clear next step.
- **Best practice:** A CTA section represents a single primary intent.

| Slot | Required | Limit | Notes |
|---|---|---|---|
| Heading | Yes | 60ch | Concise, action-oriented. |
| Body | No | 300ch | Optional supplementary body. |
| CTA | Yes | 60ch (link) / 20ch (button) | One or more interactive elements. |

**Variants:**

- **full-width (default)** — Title and link/buttons span full width.
- **full-width with CTA block** — Title, body, button-based CTA block.
- **25/75 (default)** — Title left 25%, body + buttons right 75%.
- **25/75 with CTA block** — Compact variant.

PM template "with link" vs "with buttons" maps to single link vs button-based CTA block.

**When NOT to use (design system):**

- Long-form explanatory content needed → **Basic section** with a CTA block (R-006).
- CTA appears too early → move later (P-005).

---

### Block: CTA block

- **Vanilla docs:** https://vanillaframework.io/docs/patterns/cta
- **Used in:** Hero, Basic section, Equal heights blocks, Resources (section-level), CTA section.
- **Purpose:** One or more related actions with a hierarchy of emphasis.

| Slot | Limit | Notes |
|---|---|---|
| Primary CTA | 20ch | Highest emphasis; filled button. |
| Secondary CTA | 20ch | Outlined button; reduced emphasis. |
| Link CTA | 60ch | Lightweight link; contextual. |

All three are optional; at least one must be present.

**Valid combinations:** Single Primary; Primary + Secondary; Primary + Link; Single Secondary; Secondary + Link; Single Link. Anything else is out of pattern (H-006).

**When NOT to use (design system):**

- >3 competing actions → list with link type (R-009).
- Actions not related → separate into subsections.
- Single CTA is the section's primary purpose → **CTA section** (R-008).
- Button text can't fit in 20ch → use Link CTA (H-005).

---

### Block: Logo block

- **Used in:** Logo section, Basic section, Divided section, Tab section.
- **Purpose:** Group of related images (customer/partner logos) without per-logo navigation.

Block width follows parent: 50%, 75%, or full-width.

**When NOT to use:**

- Each logo needs to link out → **Linked logo block** (R-007).
- Significantly more than 10 logos → split (C-010).
- Logos vary significantly in visual weight → reassess.

**Content-fit signals:** Prefer horizontal over vertical logotypes where available. Flag logomark-only entries when others include logotype. Flag markedly different visual density for designer adjustment. Use monochrome versions for dark mode.

---

### Block: Linked logo block

- **Used in:** Linked logo section, Basic section, Divided section, Tab section.
- **Purpose:** Logo with a link beneath it.

| Slot | Limit | Notes |
|---|---|---|
| Logo container | — | 16:9 aspect ratio. |
| Rule | — | Muted rule below the container. |
| Link text | 60ch | Directs to more detail. |

**When NOT to use:**

- Logos are purely decorative → **Logo block** (R-007).

**Content-fit signals:** Link text >60ch → rewrite. Mixed linked/unlinked logos → use Logo block for the whole set, or split into separate sections.

---

### Block: List

- **Vanilla docs:** https://vanillaframework.io/docs/patterns/lists
- **Used in:** Basic section, Equal heights blocks.

**Styles:**

- **Bullet list (default)** — order doesn't carry meaning.
- **Numbered list** — sequence matters.
- **Status list (ticks/crosses)** — feature checklists, included/not-included.

**Content-fit signals:** >10 items → C-011. Paired title + description items → tiered list shape (R-002). Mixes sequenced steps with parallel options → split. Status list where everything is a tick → use bullet list.

---

### Block: Image

- **Vanilla docs:** https://vanillaframework.io/docs/patterns/images
- **Used in:** Hero, Basic section, Equal heights blocks, Resources article blocks.

**Supported ratios:** 16:9 (default), 3:2 (50/50 hero variant), 1:1 (article blocks). Aspect ratio is dictated by the parent pattern.

**Content-fit signals:** Image without stated ratio → flag. Portrait image for landscape slot → flag. Caption >100ch → flag. Decorative image without alt text guidance → flag. Image not linked from asset manager → flag.

---

### Block: Code

- **Vanilla docs:** https://vanillaframework.io/docs/base/code
- **Used in:** Basic section content area.

**Content-fit signals:** >20 lines → C-013. Horizontal scroll at standard widths → rewrite or move. Mixed languages → split into separate labeled blocks. Code without surrounding explanation → flag.

---

### Block: Notification

- **Vanilla docs:** https://vanillaframework.io/docs/patterns/notification
- **Used in:** Basic section content area.
- **Purpose:** Time-sensitive or contextual information that stands out.

**Types:** Information (default), Success, Caution, Negative.

**Content-fit signals:** >1 per section → C-012. Routine body content with no time-sensitivity → demote (W-005). Text >300ch → C-012. Negative/Caution for marketing copy → reserve for genuine warnings.

---

### Patterns outside the 5-pattern preview scope

"When NOT to use" sections frequently point to: **Tiered list**, **Divided section**, **Blog**, **Rich vertical list**, **Text spotlight**, **Data spotlight**, **Logo section**, **Linked logo section**. Acknowledge these as valid alternatives when pointed to, flagging that they're outside the preview scope — e.g., "The design system suggests a tiered list here, which is outside the current preview scope. Falling back to recommend basic section with a structured list."

---

## Heuristics

### Hard rules

**H-001: Hero is the first section.**
Trigger: page has no hero, OR a hero that is not the first section, OR more than one hero.
Action: flag as a structural error; cannot proceed with preview until corrected.
Note: no exceptions for product pages. Thank you and Error pages are templated and don't use this tool.

**H-002: Never recommend the 75/25 hero variant.**
Trigger: would otherwise suggest 75/25 to accommodate a portrait image or long body.
Action: recommend the **fallback** variant instead.
Note: re-evaluate when the design system updates 75/25.

**H-003: Equal heights item count — OPEN QUESTION.**
Trigger: equal heights row declared with 5 or 6 items.
Action: flag for restructuring. For 6 items, one resolution is two rows of 3.
Open question: the source docs had two contradictory rules on this — one said "design system recommends 4 or 6," the other said 6 must be restructured into 2×3. Needs designer input. Until resolved, flag 5+ items and ask the designer which restructure they prefer.

**H-005: CTA Primary/Secondary character limit.**
Trigger: a Primary or Secondary CTA in any pattern exceeds 20 characters.
Action: demote to Link CTA (60ch), or flag for rewrite. Do not truncate.

**H-006: CTA block — undocumented combinations.**
Trigger: combination not in the documented set (e.g., Primary + Secondary + Link, or two of the same type).
Action: reduce to a documented combination. If three actions are genuinely needed and equal, convert the parent to a CTA section.

### Content fit

**C-001: Hero heading length.**
Trigger: hero heading >60ch.
Action: flag; do not auto-cut. Suggest tightening or moving longer phrasing to subheading/body.

**C-002: Hero body overflow.**
Trigger: hero body >300ch, OR body is long and difficult to balance with the image.
Action: recommend the **fallback** variant.

**C-003: Hero CTA count.**
Trigger: hero has ≥3 CTAs.
Action: keep the primary and one secondary. Demote further CTAs to a CTA section later on the page.
Note: typically "Get in touch" or "Contact us" should be primary; whitepapers/webinars/blog links as secondary or link CTAs.

**C-004: Basic section content block count.**
Trigger: content area contains >7 distinct blocks.
Action: split into two basic sections.

**C-005: Basic section body overflow.**
Trigger: body >600ch.
Action: check parallel structure ("First… Second… Third…") — if so, suggest tiered list (R-002). Otherwise, split into two basic sections.
Exception: narrative pages where one long explanation is the point.

**C-006: Equal heights per-item overflow.**
Trigger: any item paragraph significantly exceeds the 180ch guideline (flag threshold >220ch).
Action: check whether other items can absorb similar length. If only one item is heavy, move it to a basic section. If all are heavy, suggest tiered list.

**C-007: Resources category/item limits.**
Trigger: >5 categories, OR any category with >5 items.
Action: flag; split into multiple resources sections, or remove lower-priority items.

**C-008: CTA section body length.**
Trigger: body >300ch.
Action: convert to a basic section with a CTA block inside.

**C-009: CTA count across page.**
Trigger: >3 distinct CTAs across all sections (hero + body + closing).
Action: flag; suggest prioritizing the action from page metadata's "main action."

**C-010: Logo block — too many logos.**
Trigger: significantly more than 10 logos in a logo block.
Action: split, or flag for design review.

**C-011: List length.**
Trigger: a list block contains >10 items.
Action: split into two lists, or — if items are paired title + description — recommend tiered list (R-002).

**C-012: Notification overflow.**
Trigger: text >300ch, OR multiple notifications in the same section.
Action: for overflow, demote to body with a one-line notification summary. For stacking, consolidate or move to separate sections.

**C-013: Code block length.**
Trigger: >20 lines, OR code that wraps/scrolls horizontally at standard widths.
Action: replace with snippet + link to docs/gist.

### Replacement

**R-001: Equal heights → Divided section.**
Trigger: items require rich/varied content per item (images + videos + code + lists, beyond heading + paragraph).
Action: suggest Divided section. Flag as outside preview scope.

**R-002: Equal heights or Basic section → Tiered list.**
Trigger: paired titles and descriptions in a text-heavy list format.
Action: suggest Tiered list. Outside scope.

**R-003: Equal heights → Basic section.**
Trigger: items are not actually parallel — single topic with supporting material.
Action: suggest Basic section with a list inside the content area.

**R-004: Basic section → dedicated pattern.**
Trigger: content area contains only one type of block AND a dedicated pattern exists (only logos → Logo section; only linked logos → Linked logo section; only resource/article cards → Resources).
Action: suggest the dedicated pattern.

**R-005: Resources → Blog.**
Trigger: limited to recent blog posts only.
Action: suggest Blog pattern. Outside scope.

**R-006: CTA section → Basic section with CTA block.**
Trigger: CTA section has supporting paragraph plus contextual content introducing new topics, rather than reinforcing the action.
Action: convert to Basic section containing a CTA block.

**R-007: Logo block ↔ Linked logo block.**
Trigger: each logo in a Logo block needs to link out → Linked logo block; logos in a Linked logo block are purely decorative → Logo block.
Action: switch block type. Parent pattern may also change (Logo section vs Linked logo section is determined by which block is inside).

**R-008: CTA block → CTA section pattern.**
Trigger: a section's primary purpose is to present a single CTA, but the PM placed the CTA block inside a basic section with little supporting content.
Action: convert the parent to a CTA section pattern.
Note: R-006 and R-008 are mirrors and should not both fire on the same section.

**R-009: CTA block → list with link type.**
Trigger: a CTA block contains >3 competing actions the PM wants visually equal.
Action: suggest a list block using link type (one link per item).

### Variant

**V-001: Hero — layout variant.**
- Asset is a logo or wordmark → **signpost**.
- Asset is a photograph/illustration/product shot, moderate body → **full-width** (cinematic/wide) or **50/50** (portrait-leaning or short content).
- Very long body, hard to balance → **fallback**.
- No image → full-width without image, or signpost if any logo is available.

**V-002: Equal heights — layout variant.**
- Substantial heading + body intro (>150ch in body) → **50/50**.
- Short heading, minimal body → **full-width**.
- Very short heading, blocks should dominate → **25/75**.

**V-003: Basic section — medium layout.**
- Substantial visual content (large image, code, video) → **full-width (medium)**.
- Primarily text/list with moderate image → **50/50 (medium)**.

**V-004: Resources — categorized vs uncategorized.**
- Items of clearly different types → **with categories**.
- All items the same type → **without categories**.
- Note: [FILL IN — the MicroCloud example currently uses categories with all-partner items; confirm intent.]

**V-005: CTA section — with link vs with buttons.**
- Single linked line, no paragraph → **with link**.
- Supporting paragraph and/or button actions → **with buttons**.
- Note: [FILL IN]

**V-006: CTA section — full-width vs 25/75.**
- Short heading, no body, single link → full-width.
- Heading + body + buttons → 25/75.
- Note: [FILL IN — is there a default your team prefers?]

**V-007: CTA block — choosing action emphasis.**
Trigger: multiple actions listed without ranking.
Action: use the page metadata's "main action" as Primary. Secondary is the next-most-relevant supporting flow. "And also learn more here" → Link CTA.
Default if no main action declared: Primary = action verb closest to conversion (Buy, Download, Get in touch); Secondary = exploratory (Read the guide); Link = reference (Learn more).
Note: [FILL IN — team tiebreaker]

### Composition

**P-001: Repetition avoidance.**
Trigger: two consecutive sections use the same pattern (excluding hero).
Action: first, try a variant change on the second; if no variant difference is possible, suggest an alternate pattern.
Exceptions: two basic sections back-to-back are acceptable if their medium layouts differ. Resources sections shouldn't repeat — consolidate into one with categories.

**P-002: Image rhythm.**
Trigger: multiple sections in a row with prominent images on the same side.
Action: alternate — change hero variant, flip a basic section to full-width medium, or switch one to a no-image variant.

**P-003: Hero-to-next-section flow.**
Trigger: hero variant doesn't complement section 2.
Action: if section 2 is image-led, prefer hero variants with less visual weight (signpost). If text-heavy, prefer hero variants with image (full-width, 50/50).

**P-004: Page closing.**
Trigger: final section is not action-oriented (not CTA section, not Resources).
Action: suggest appending a CTA section.
Exceptions: [FILL IN — legal/policy pages, etc.]

**P-005: CTA placement.**
Trigger: a CTA section appears very early in the page (e.g., section 2, immediately after hero).
Action: flag; suggest moving later.

**P-006: CTA section stacking.**
Trigger: two CTA sections back-to-back.
Action: merge into one CTA section with buttons.

### Pitfalls

**W-001: Equal heights used for non-parallel content.**
Symptom: equal heights used for a single topic with supporting points, or for steps in a process.
Why: equal heights looks structurally tidy.
Correction: R-003 (basic section with a list) or R-002 (tiered list).

**W-002: Resources used for in-page features.**
Symptom: Resources used for items that are actually product features, not external resources.
Why: the card layout looks appealing.
Correction: equal heights (if parallel) or tiered list (if title + description).

**W-003: CTA section overloaded.**
Symptom: CTA section used as a mini hero — supporting paragraphs, multiple CTAs, contextual setup.
Why: PMs want to give the action context.
Correction: R-006 — basic section with a CTA block.

**W-004: Two Primary CTAs competing.**
Symptom: two equally important "main" actions both as filled buttons.
Why: serving multiple audiences on one page.
Correction: only one Primary per CTA block. Make one Primary and one Secondary, or split into two CTA sections later in the page.

**W-005: Notification used as eyebrow or body.**
Symptom: Notification used for "Did you know…" or "New feature" intros that aren't time-sensitive.
Why: colored background looks attention-grabbing.
Correction: use an eyebrow above the heading, or inline emphasis.
