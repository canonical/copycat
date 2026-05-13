/* Copycat — doc-to-page UI */

const PATTERNS = [
  { value: "hero",              label: "Hero" },
  { value: "basic-section",     label: "Basic Section" },
  { value: "cta-section",       label: "CTA Section" },
  { value: "resources",         label: "Resources" },
  { value: "equal-heights-row", label: "Equal Heights Row" },
  { value: "metadata",          label: "Metadata (skip)" },
];

let state = {
  sections: [],
  generatedHtml: "",
  debug: {},
};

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
const debugParsed     = document.getElementById("debug-parsed");
const debugRaw        = document.getElementById("debug-raw");

function showStep(n) {
  step1.style.display = n === 1 ? "" : "none";
  step2.style.display = n === 2 ? "" : "none";
  step3.style.display = n === 3 ? "" : "none";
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
  const parts = [];
  const d = section.data || {};
  if (section.pattern === "metadata") return "(page metadata — not rendered)";
  if (d.body) parts.push(d.body);
  if (d.items && d.items.length)
    parts.push(d.items.map(i => i.title || i.body).filter(Boolean).slice(0, 3).join(" | "));
  if (d.resources && d.resources.length)
    parts.push(d.resources.map(r => r.title).filter(Boolean).slice(0, 3).join(" | "));
  if (section.paragraphs && section.paragraphs.length)
    parts.push(section.paragraphs[0]);
  if (section.list_items && section.list_items.length)
    parts.push(section.list_items.slice(0, 3).map(i => `• ${i}`).join("  "));
  return parts.join(" — ") || "(no body text)";
}

function renderDebug() {
  if (debugParsed) {
    debugParsed.textContent = JSON.stringify(state.debug.parsed_sections || [], null, 2);
  }
  if (debugRaw) {
    const info = {
      document_title: state.debug.document_title,
      total_elements: state.debug.total_elements,
      total_sections: state.debug.total_sections,
      raw_elements: state.debug.raw_elements || [],
    };
    debugRaw.textContent = JSON.stringify(info, null, 2);
  }
}

function renderSections(sections) {
  sectionsList.innerHTML = sections.map((s, idx) => `
    <div class="p-card section-card" data-idx="${idx}" style="margin-bottom:1.5rem;">
      <div class="row">
        <div class="col-7">
          <span class="pattern-badge" id="badge-${idx}">${s.pattern}</span>
          <h3 class="p-heading--5" style="margin-bottom:0.25rem;">${escHtml(s.heading)}</h3>
          <p class="content-preview">${escHtml(contentPreview(s))}</p>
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

function onPatternChange(select) {
  const idx = parseInt(select.dataset.idx, 10);
  state.sections[idx].pattern = select.value;
  const badge = document.getElementById(`badge-${idx}`);
  if (badge) badge.textContent = select.value;
}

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
    console.log("[copycat] API response:", data);

    if (!res.ok || data.error) {
      setStatus(step1Status, "error", data.error || "Parse failed.");
      return;
    }

    state.sections = data.sections;
    state.debug = data.debug || {};
    state.debug.parsed_sections = data.parsed_sections || [];

    console.log("[copycat] Parsed sections:", data.parsed_sections);
    console.log("[copycat] Debug info:", data.debug);
    console.log("[copycat] AI mappings:", data.sections);

    const hero = state.sections.find(s => s.pattern === "hero");
    const metaSection = (data.parsed_sections || []).find(s => s.pattern === "metadata");
    const metaTitle = metaSection?.metadata?.title || metaSection?.heading;
    if (metaTitle && !pageTitleInput.value) {
      pageTitleInput.value = metaTitle;
    } else if (hero && !pageTitleInput.value) {
      pageTitleInput.value = hero.heading;
    }

    renderSections(state.sections);
    renderDebug();
    setStatus(step1Status, "", "");
    showStep(2);
  } catch (err) {
    setStatus(step1Status, "error", `Network error: ${err.message}`);
  } finally {
    parseBtn.disabled = false;
  }
});

genBtn.addEventListener("click", async () => {
  genBtn.disabled = true;
  setStatus(step2Status, "loading", "Generating page…");
  console.log("[copycat] Generating page with sections:", state.sections);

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
    previewFrame.srcdoc = data.html;

    console.log("[copycat] Generated HTML length:", data.html.length);

    setStatus(step2Status, "", "");
    showStep(3);
  } catch (err) {
    setStatus(step2Status, "error", `Network error: ${err.message}`);
  } finally {
    genBtn.disabled = false;
  }
});

backBtn.addEventListener("click", () => {
  setStatus(step2Status, "", "");
  showStep(1);
});

backToReviewBtn.addEventListener("click", () => showStep(2));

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
