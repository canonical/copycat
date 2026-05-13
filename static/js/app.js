/* Copycat — doc-to-page UI */

const PATTERNS = [
  { value: "hero",          label: "Hero" },
  { value: "basic-section", label: "Basic Section" },
  { value: "cta-section",   label: "CTA Section" },
  { value: "resources",     label: "Resources" },
];

// ── State ────────────────────────────────────────────────────────────
let state = {
  sections: [],   // array of section objects from /api/parse
  generatedHtml: "",
};

// ── DOM refs ─────────────────────────────────────────────────────────
const step1    = document.getElementById("step-1");
const step2    = document.getElementById("step-2");
const step3    = document.getElementById("step-3");
const parseBtn = document.getElementById("parse-btn");
const genBtn   = document.getElementById("generate-btn");
const backBtn  = document.getElementById("back-btn");
const backToReviewBtn = document.getElementById("back-to-review-btn");
const downloadBtn     = document.getElementById("download-btn");
const docUrlInput     = document.getElementById("doc-url");
const pageTitleInput  = document.getElementById("page-title");
const sectionsList    = document.getElementById("sections-list");
const step1Status     = document.getElementById("step-1-status");
const step2Status     = document.getElementById("step-2-status");
const previewFrame    = document.getElementById("preview-frame");

// ── Helpers ───────────────────────────────────────────────────────────

function showStep(n) {
  step1.style.display = n === 1 ? "" : "none";
  step2.style.display = n === 2 ? "" : "none";
  step3.style.display = n === 3 ? "" : "none";
}

function setStatus(el, type, message) {
  // type: "info" | "error" | "loading" | ""
  if (!message) { el.innerHTML = ""; return; }
  const icons = { error: "✖", info: "ℹ", loading: "" };
  const colors = { error: "#c7162b", info: "#0066cc", loading: "#333" };
  el.innerHTML = `
    <div style="display:flex;align-items:center;gap:0.5rem;color:${colors[type] || "#333"}">
      ${type === "loading" ? '<span class="spinner"></span>' : `<strong>${icons[type]}</strong>`}
      <span>${message}</span>
    </div>`;
}

function patternSelectOptions(currentValue) {
  return PATTERNS.map(p =>
    `<option value="${p.value}"${p.value === currentValue ? " selected" : ""}>${p.label}</option>`
  ).join("");
}

function contentPreview(section) {
  const parts = [];
  const d = section.data || {};
  if (d.body) parts.push(d.body);
  if (d.list_items && d.list_items.length)
    parts.push(d.list_items.slice(0, 3).map(i => `• ${i}`).join("  "));
  return parts.join(" — ") || "(no body text)";
}

// ── Render section review cards ───────────────────────────────────────

function renderVariantBadge(variant) {
  if (!variant) return "";
  return `<span class="variant-badge">${escHtml(variant)}</span>`;
}

function renderIdealPattern(s) {
  if (!s.ideal_pattern || s.ideal_pattern === s.pattern) return "";
  return `<span class="ideal-pattern-note">ideal: ${escHtml(s.ideal_pattern)}</span>`;
}

function renderIssues(issues) {
  if (!issues || !issues.length) return "";
  return `<ul class="section-issues">${issues.map(i => `<li>${escHtml(i)}</li>`).join("")}</ul>`;
}

function renderHeuristics(heuristics) {
  if (!heuristics || !heuristics.length) return "";
  return `<div class="heuristic-tags">${heuristics.map(h => `<span class="heuristic-tag">${escHtml(h)}</span>`).join("")}</div>`;
}

function renderSections(sections) {
  sectionsList.innerHTML = sections.map((s, idx) => `
    <div class="p-card section-card" data-idx="${idx}">
      <div class="row">
        <div class="col-7">
          <div class="section-badges">
            <span class="pattern-badge" id="badge-${idx}">${escHtml(s.pattern)}</span>
            ${renderVariantBadge(s.variant)}
            ${renderIdealPattern(s)}
          </div>
          <h3 class="p-heading--5" style="margin-bottom:0.25rem;">${escHtml(s.heading)}</h3>
          <p class="content-preview">${escHtml(contentPreview(s))}</p>
          ${renderIssues(s.issues)}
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
          <p class="reasoning">${escHtml(s.reasoning || "")}</p>
          ${renderHeuristics(s.heuristics)}
        </div>
      </div>
    </div>
  `).join("");
}

function escHtml(str) {
  const d = document.createElement("div");
  d.textContent = str || "";
  return d.innerHTML;
}

// ── Event: pattern dropdown changed ──────────────────────────────────

function onPatternChange(select) {
  const idx = parseInt(select.dataset.idx, 10);
  state.sections[idx].pattern = select.value;
  const badge = document.getElementById(`badge-${idx}`);
  if (badge) badge.textContent = select.value;
}

// ── Event: Parse button ───────────────────────────────────────────────

parseBtn.addEventListener("click", async () => {
  const url = docUrlInput.value.trim();
  if (!url) {
    setStatus(step1Status, "error", "Please enter a Google Docs URL.");
    return;
  }

  parseBtn.disabled = true;
  setStatus(step1Status, "loading", "Fetching and parsing document…");

  try {
    const res = await fetch("/api/parse", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url }),
    });
    const data = await res.json();

    if (!res.ok || data.error) {
      setStatus(step1Status, "error", data.error || "Parse failed.");
      return;
    }

    state.sections = data.sections;

    // Pre-fill page title from the first hero heading if present
    const hero = state.sections.find(s => s.pattern === "hero");
    if (hero && !pageTitleInput.value) {
      pageTitleInput.value = hero.heading;
    }

    renderSections(state.sections);
    setStatus(step1Status, "", "");
    showStep(2);
  } catch (err) {
    setStatus(step1Status, "error", `Network error: ${err.message}`);
  } finally {
    parseBtn.disabled = false;
  }
});

// ── Event: Generate button ────────────────────────────────────────────

genBtn.addEventListener("click", async () => {
  genBtn.disabled = true;
  setStatus(step2Status, "loading", "Generating page…");

  try {
    const res = await fetch("/api/generate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        sections: state.sections,
        page_title: pageTitleInput.value || "Generated Page",
      }),
    });
    const data = await res.json();

    if (!res.ok || data.error) {
      setStatus(step2Status, "error", data.error || "Generation failed.");
      return;
    }

    state.generatedHtml = data.html;

    // Write HTML into the iframe via srcdoc
    previewFrame.srcdoc = data.html;

    setStatus(step2Status, "", "");
    showStep(3);
  } catch (err) {
    setStatus(step2Status, "error", `Network error: ${err.message}`);
  } finally {
    genBtn.disabled = false;
  }
});

// ── Event: Back buttons ───────────────────────────────────────────────

backBtn.addEventListener("click", () => {
  setStatus(step2Status, "", "");
  showStep(1);
});

backToReviewBtn.addEventListener("click", () => showStep(2));

// ── Event: Download ───────────────────────────────────────────────────

downloadBtn.addEventListener("click", () => {
  if (!state.generatedHtml) return;
  const blob = new Blob([state.generatedHtml], { type: "text/html" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = `${(pageTitleInput.value || "page").toLowerCase().replace(/\s+/g, "-")}.html`;
  a.click();
  URL.revokeObjectURL(a.href);
});

// ── Init ──────────────────────────────────────────────────────────────
showStep(1);
