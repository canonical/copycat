/* Copycat — 3-step doc-to-page UI */

const PATTERNS = [
  { value: "hero",              label: "Hero" },
  { value: "basic-section",     label: "Basic Section" },
  { value: "cta-section",       label: "CTA Section" },
  { value: "resources",         label: "Resources" },
  { value: "equal-heights-row", label: "Equal Heights Row" },
  { value: "metadata",          label: "Metadata (skip)" },
];

let state = {
  parsedSections: [],
  reviewedSections: [],
  generatedHtml: "",
  debug: {},
};

const step1El      = document.getElementById("step-1");
const step2El      = document.getElementById("step-2");
const step3El      = document.getElementById("step-3");
const parseBtn     = document.getElementById("parse-btn");
const back1Btn     = document.getElementById("back-1-btn");
const reviewBtn    = document.getElementById("review-btn");
const generateBtn  = document.getElementById("generate-btn");
const back2Btn     = document.getElementById("back-2-btn");
const downloadBtn   = document.getElementById("download-btn");
const docUrlInput   = document.getElementById("doc-url");
const pageTitleInput = document.getElementById("page-title");
const parsedOutput  = document.getElementById("parsed-output");
const parsedJson    = document.getElementById("parsed-json");
const reviewOutput  = document.getElementById("review-output");
const sectionsList  = document.getElementById("sections-list");
const step1Status   = document.getElementById("step-1-status");
const step2Status   = document.getElementById("step-2-status");
const debugRaw      = document.getElementById("debug-raw");
const previewFrame  = document.getElementById("preview-frame");

function showStep(n) {
  [step1El, step2El, step3El].forEach((el, i) => {
    el.classList.toggle("active", i + 1 === n);
  });
  for (let i = 1; i <= 3; i++) {
    const dot = document.getElementById(`dot-${i}`);
    const label = document.getElementById(`label-${i}`);
    dot.className = "step-dot" + (i === n ? " active" : i < n ? " done" : "");
    label.className = "step-label" + (i === n ? " active" : "");
  }
}

function setStatus(el, type, message) {
  if (!message) { el.innerHTML = ""; return; }
  const typeMap = { error: "negative", info: "caution", loading: "information" };
  if (type === "loading") {
    el.innerHTML = `
      <div class="p-notification--${typeMap[type]}">
        <div class="p-notification__content">
          <div class="p-notification__message">
            <span class="spinner"></span> ${escHtml(message)}
          </div>
        </div>
      </div>`;
  } else {
    el.innerHTML = `
      <div class="p-notification--${typeMap[type]}">
        <div class="p-notification__content">
          <h5 class="p-notification__title">${type === "error" ? "Error" : "Info"}</h5>
          <p class="p-notification__message">${escHtml(message)}</p>
        </div>
      </div>`;
  }
}

function patternSelectOptions(currentValue) {
  return PATTERNS.map(p =>
    `<option value="${p.value}"${p.value === currentValue ? " selected" : ""}>${p.label}</option>`
  ).join("");
}

function contentPreview(section) {
  const d = section.data || {};
  if (section.pattern === "metadata") return "(page metadata — not rendered)";
  if (d.body) return d.body.substring(0, 120);
  if (d.items && d.items.length)
    return d.items.map(i => i.title || i.body).filter(Boolean).slice(0, 3).join(" | ");
  if (d.resources && d.resources.length)
    return d.resources.map(r => r.title).filter(Boolean).slice(0, 3).join(" | ");
  if (section.paragraphs && section.paragraphs.length)
    return section.paragraphs[0].substring(0, 120);
  return "(no body text)";
}

function renderParsedSections() {
  parsedJson.textContent = JSON.stringify(state.parsedSections, null, 2);
  parsedOutput.style.display = state.parsedSections.length ? "" : "none";
}

function renderReviewedSections(sections) {
  sectionsList.innerHTML = sections.map((s, idx) => `
    <div class="p-card section-card" data-idx="${idx}" style="margin-bottom:1.5rem;">
      <div class="row">
        <div class="col-7">
          <span class="pattern-badge" id="badge-${idx}">${escHtml(s.pattern)}</span>
          ${s.variant ? `<span class="variant-badge">${escHtml(s.variant)}</span>` : ""}
          <h3 class="p-heading--5" style="margin-bottom:0.25rem;">${escHtml(s.heading)}</h3>
          <p class="content-preview">${escHtml(contentPreview(s))}</p>
          ${s.reasoning ? `<p class="reasoning">${escHtml(s.reasoning)}</p>` : ""}
        </div>
        <div class="col-5">
          <label class="p-form__label" for="pattern-${idx}">Pattern</label>
          <select
            id="pattern-${idx}"
            class="p-form__control"
            data-idx="${idx}"
            onchange="onPatternChange(this)"
          >
            ${patternSelectOptions(s.pattern)}
          </select>
        </div>
      </div>
    </div>
  `).join("");
  reviewOutput.style.display = sections.length ? "" : "none";
}

function escHtml(str) {
  const d = document.createElement("div");
  d.textContent = str || "";
  return d.innerHTML;
}

function onPatternChange(select) {
  const idx = parseInt(select.dataset.idx, 10);
  state.reviewedSections[idx].pattern = select.value;
  const badge = document.getElementById(`badge-${idx}`);
  if (badge) badge.textContent = select.value;
}

// Step 1: Parse
parseBtn.addEventListener("click", async () => {
  const url = docUrlInput.value.trim();
  if (!url) {
    setStatus(step1Status, "error", "Please enter a Google Docs URL.");
    return;
  }

  parseBtn.disabled = true;
  setStatus(step1Status, "loading", "Fetching and parsing document…");
  console.log("[copycat] Parsing URL:", url);

  try {
    const res = await fetch("/api/parse", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url }),
    });
    const data = await res.json();
    console.log("[copycat] Parse response:", data);

    if (!res.ok || data.error) {
      setStatus(step1Status, "error", data.error || "Parse failed.");
      return;
    }

    state.parsedSections = data.sections;
    state.debug = data.debug || {};

    renderParsedSections();
    setStatus(step1Status, "", "");

    if (debugRaw) {
      debugRaw.textContent = JSON.stringify({
        document_title: state.debug.document_title,
        total_elements: state.debug.total_elements,
        total_sections: state.debug.total_sections,
        raw_elements: state.debug.raw_elements || [],
      }, null, 2);
    }

    const metaSection = state.parsedSections.find(s => s.pattern === "metadata");
    const metaTitle = metaSection?.metadata?.title || metaSection?.heading;
    if (metaTitle && !pageTitleInput.value) {
      pageTitleInput.value = metaTitle;
    }

    showStep(2);
  } catch (err) {
    setStatus(step1Status, "error", `Network error: ${err.message}`);
  } finally {
    parseBtn.disabled = false;
  }
});

// Step 2: Review
reviewBtn.addEventListener("click", async () => {
  reviewBtn.disabled = true;
  setStatus(step2Status, "loading", "Agent is reviewing sections against Vanilla heuristics…");
  console.log("[copycat] Sending sections to agent:", state.parsedSections);

  try {
    const res = await fetch("/api/review", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ sections: state.parsedSections }),
    });
    const data = await res.json();
    console.log("[copycat] Review response:", data);

    if (!res.ok || data.error) {
      setStatus(step2Status, "error", data.error || "Review failed.");
      return;
    }

    state.reviewedSections = data.sections;
    renderReviewedSections(state.reviewedSections);
    setStatus(step2Status, "", "");
  } catch (err) {
    setStatus(step2Status, "error", `Network error: ${err.message}`);
  } finally {
    reviewBtn.disabled = false;
  }
});

// Step 3: Generate
generateBtn.addEventListener("click", async () => {
  generateBtn.disabled = true;
  setStatus(step2Status, "loading", "Generating page…");
  console.log("[copycat] Generating page with sections:", state.reviewedSections);

  try {
    const res = await fetch("/api/generate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        sections: state.reviewedSections,
        page_title: pageTitleInput.value || "Generated Page",
      }),
    });
    const data = await res.json();

    if (!res.ok || data.error) {
      setStatus(step2Status, "error", data.error || "Generation failed.");
      return;
    }

    state.generatedHtml = data.html;
    previewFrame.srcdoc = data.html;
    console.log("[copycat] Generated HTML length:", data.html.length);

    setStatus(step2Status, "", "");
    showStep(3);
  } catch (err) {
    setStatus(step2Status, "error", `Network error: ${err.message}`);
  } finally {
    generateBtn.disabled = false;
  }
});

// Navigation
back1Btn.addEventListener("click", () => {
  setStatus(step2Status, "", "");
  showStep(1);
});

back2Btn.addEventListener("click", () => showStep(2));

downloadBtn.addEventListener("click", () => {
  if (!state.generatedHtml) return;
  const blob = new Blob([state.generatedHtml], { type: "text/html" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = `${(pageTitleInput.value || "page").toLowerCase().replace(/\s+/g, "-")}.html`;
  a.click();
  URL.revokeObjectURL(a.href);
});

showStep(1);
