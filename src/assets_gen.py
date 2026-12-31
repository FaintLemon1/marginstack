"""Generates static frontend assets (CSS, interactive calculator JS, SVG favicon)."""

from __future__ import annotations
import json
from typing import Any


FAVICON_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" fill="none">
  <rect width="64" height="64" rx="14" fill="#0F172A"/>
  <path d="M16 44V28L27 20L37 30L48 18V44H16Z" fill="#10B981" fill-opacity="0.22"/>
  <path d="M16 38L27 26L36 34L48 20" stroke="#10B981" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>
  <circle cx="48" cy="20" r="4" fill="#34D399"/>
</svg>
"""


STYLES_CSS = """:root {
  --bg: #0b1120;
  --bg-card: #111827;
  --bg-elevated: #1e293b;
  --bg-soft: rgba(30, 41, 59, 0.55);
  --border: #263248;
  --text: #f8fafc;
  --text-muted: #94a3b8;
  --accent: #10b981;
  --accent-hover: #059669;
  --accent-soft: rgba(16, 185, 129, 0.14);
  --danger: #f43f5e;
  --danger-soft: rgba(244, 63, 94, 0.14);
  --amber: #f59e0b;
  --indigo: #6366f1;
  --radius: 14px;
  --shadow: 0 18px 40px -15px rgba(0, 0, 0, 0.55);
}

* { box-sizing: border-box; margin: 0; padding: 0; }

html {
  font-family: -apple-system, BlinkMacSystemFont, "Inter", "Segoe UI", Roboto, sans-serif;
  background: var(--bg);
  color: var(--text);
  line-height: 1.6;
  scroll-behavior: smooth;
}

body {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  font-variant-numeric: tabular-nums;
}

a { color: #38bdf8; text-decoration: none; transition: color 0.15s ease; }
a:hover { color: #7dd3fc; }

.container {
  width: 100%;
  max-width: 1160px;
  margin: 0 auto;
  padding: 0 1.25rem;
}

/* Header & Navigation */
.site-header {
  position: sticky;
  top: 0;
  z-index: 50;
  background: rgba(11, 17, 32, 0.88);
  backdrop-filter: blur(12px);
  border-bottom: 1px solid var(--border);
}

.nav-inner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  min-height: 64px;
  flex-wrap: wrap;
  padding: 0.5rem 0;
}

.brand {
  display: inline-flex;
  align-items: center;
  gap: 0.6rem;
  font-weight: 800;
  font-size: 1.2rem;
  color: var(--text);
  letter-spacing: -0.02em;
}
.brand:hover { color: var(--text); }
.brand-dot {
  width: 11px;
  height: 11px;
  border-radius: 50%;
  background: var(--accent);
  box-shadow: 0 0 12px var(--accent);
}

.nav-links {
  display: flex;
  align-items: center;
  gap: 1.1rem;
  flex-wrap: wrap;
  font-size: 0.9rem;
}
.nav-links a { color: var(--text-muted); font-weight: 500; }
.nav-links a:hover { color: var(--text); }
.nav-cta {
  background: var(--accent-soft);
  color: #34d399 !important;
  border: 1px solid rgba(16, 185, 129, 0.35);
  padding: 0.38rem 0.85rem;
  border-radius: 999px;
  font-weight: 600 !important;
}
.nav-cta:hover { background: rgba(16, 185, 129, 0.25); }

/* Disclosure bar */
.disclosure-bar {
  background: rgba(15, 23, 42, 0.9);
  border-bottom: 1px solid rgba(38, 50, 72, 0.6);
  font-size: 0.76rem;
  color: var(--text-muted);
  text-align: center;
  padding: 0.35rem 1rem;
}

/* Hero & Headings */
.hero {
  padding: 2.75rem 0 1.75rem;
}
.breadcrumbs {
  font-size: 0.82rem;
  color: var(--text-muted);
  margin-bottom: 0.85rem;
  display: flex;
  flex-wrap: wrap;
  gap: 0.4rem;
}
.badge-pill {
  display: inline-flex;
  align-items: center;
  gap: 0.4rem;
  background: var(--accent-soft);
  color: #34d399;
  border: 1px solid rgba(16, 185, 129, 0.3);
  font-size: 0.78rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  padding: 0.28rem 0.75rem;
  border-radius: 999px;
  margin-bottom: 0.85rem;
}
h1 {
  font-size: clamp(1.85rem, 3.6vw, 2.75rem);
  line-height: 1.16;
  font-weight: 800;
  letter-spacing: -0.03em;
  margin-bottom: 0.85rem;
}
.subtitle {
  font-size: 1.08rem;
  color: var(--text-muted);
  max-width: 780px;
}

/* Calculator App Card */
.calc-shell {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 1.6rem;
  box-shadow: var(--shadow);
  margin: 1.5rem 0 2.25rem;
}

.cat-tabs {
  display: flex;
  gap: 0.5rem;
  flex-wrap: wrap;
  margin-bottom: 1.4rem;
  padding-bottom: 1rem;
  border-bottom: 1px solid var(--border);
}
.cat-tab {
  background: var(--bg-elevated);
  color: var(--text-muted);
  border: 1px solid var(--border);
  padding: 0.48rem 0.9rem;
  border-radius: 8px;
  font-size: 0.86rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.15s ease;
}
.cat-tab:hover { color: var(--text); border-color: #475569; }
.cat-tab.active {
  background: var(--accent-soft);
  color: #34d399;
  border-color: var(--accent);
}

.controls-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
  gap: 1.35rem;
  margin-bottom: 1.35rem;
}
.control-box {
  background: var(--bg-soft);
  border: 1px solid var(--border);
  border-radius: 11px;
  padding: 1.05rem 1.2rem;
}
.control-header {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  margin-bottom: 0.65rem;
  gap: 0.5rem;
}
.control-label {
  font-size: 0.88rem;
  font-weight: 600;
  color: var(--text-muted);
}
.control-val {
  font-size: 1.35rem;
  font-weight: 800;
  color: var(--text);
}
input[type="range"] {
  width: 100%;
  accent-color: var(--accent);
  cursor: pointer;
  height: 6px;
}
.control-toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 0.75rem;
  margin-bottom: 1.25rem;
  font-size: 0.86rem;
  color: var(--text-muted);
}
.period-toggle {
  display: inline-flex;
  background: var(--bg-elevated);
  border: 1px solid var(--border);
  border-radius: 8px;
  overflow: hidden;
}
.period-btn {
  background: transparent;
  color: var(--text-muted);
  border: none;
  padding: 0.4rem 0.8rem;
  font-size: 0.82rem;
  font-weight: 600;
  cursor: pointer;
}
.period-btn.active {
  background: var(--accent);
  color: #042f2e;
}
.share-btn {
  background: var(--bg-elevated);
  color: var(--text);
  border: 1px solid var(--border);
  padding: 0.4rem 0.8rem;
  border-radius: 8px;
  font-size: 0.82rem;
  font-weight: 600;
  cursor: pointer;
}
.share-btn:hover { border-color: #64748b; }

/* Winner Banner */
.winner-callout {
  background: linear-gradient(135deg, rgba(16, 185, 129, 0.16), rgba(99, 102, 241, 0.12));
  border: 1px solid rgba(16, 185, 129, 0.4);
  border-radius: 12px;
  padding: 1.15rem 1.35rem;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  flex-wrap: wrap;
  margin-bottom: 1.35rem;
}
.winner-text h3 {
  font-size: 1.12rem;
  font-weight: 800;
  color: #ecfdf5;
  margin-bottom: 0.2rem;
}
.winner-text p {
  font-size: 0.9rem;
  color: #cbd5e1;
}

/* Buttons */
.btn-primary {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 0.4rem;
  background: var(--accent);
  color: #022c22 !important;
  font-weight: 800;
  font-size: 0.92rem;
  padding: 0.7rem 1.2rem;
  border-radius: 9px;
  border: none;
  cursor: pointer;
  transition: transform 0.12s ease, background 0.15s ease;
  white-space: nowrap;
}
.btn-primary:hover {
  background: #34d399;
  transform: translateY(-1px);
}
.btn-secondary {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  background: var(--bg-elevated);
  color: var(--text) !important;
  border: 1px solid var(--border);
  font-weight: 600;
  font-size: 0.86rem;
  padding: 0.58rem 1rem;
  border-radius: 8px;
}
.btn-secondary:hover { border-color: #64748b; }

/* Result Rows / Cards */
.results-list {
  display: flex;
  flex-direction: column;
  gap: 0.85rem;
}
.result-row {
  background: rgba(15, 23, 42, 0.75);
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 1.05rem 1.2rem;
  display: grid;
  grid-template-columns: 1.5fr 1.6fr auto;
  align-items: center;
  gap: 1.1rem;
}
.result-row.is-best {
  border-color: rgba(16, 185, 129, 0.6);
  background: rgba(16, 185, 129, 0.06);
}
.result-row.is-focus {
  border-color: rgba(99, 102, 241, 0.65);
}
@media (max-width: 820px) {
  .result-row {
    grid-template-columns: 1fr;
  }
}

.plat-title {
  display: flex;
  align-items: center;
  gap: 0.55rem;
  flex-wrap: wrap;
  font-weight: 800;
  font-size: 1.05rem;
}
.tier-tag {
  font-size: 0.74rem;
  font-weight: 600;
  color: var(--text-muted);
  background: var(--bg-elevated);
  padding: 0.16rem 0.55rem;
  border-radius: 6px;
}
.best-tag {
  font-size: 0.72rem;
  font-weight: 800;
  color: #022c22;
  background: #34d399;
  padding: 0.15rem 0.55rem;
  border-radius: 6px;
  text-transform: uppercase;
}
.fee-sub {
  font-size: 0.81rem;
  color: var(--text-muted);
  margin-top: 0.25rem;
}

.cost-meter-wrap {
  display: flex;
  flex-direction: column;
  gap: 0.35rem;
}
.cost-numbers {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  font-size: 0.88rem;
}
.cost-main {
  font-size: 1.2rem;
  font-weight: 800;
  color: var(--text);
}
.cost-save {
  font-size: 0.8rem;
  font-weight: 700;
  color: #34d399;
}
.cost-lose {
  font-size: 0.8rem;
  font-weight: 700;
  color: #fb7185;
}
.bar-track {
  width: 100%;
  height: 8px;
  background: #1e293b;
  border-radius: 999px;
  overflow: hidden;
}
.bar-fill {
  height: 100%;
  border-radius: 999px;
  background: var(--accent);
  transition: width 0.2s ease;
}
.bar-fill.expensive { background: var(--danger); }

.row-actions {
  display: flex;
  align-items: center;
  gap: 0.55rem;
  flex-wrap: wrap;
}

/* Content Sections, Grids & Tables */
.section {
  margin: 2.75rem 0;
}
.section h2 {
  font-size: 1.55rem;
  font-weight: 800;
  letter-spacing: -0.02em;
  margin-bottom: 0.65rem;
}
.section-lead {
  color: var(--text-muted);
  margin-bottom: 1.25rem;
}

.card-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(290px, 1fr));
  gap: 1.1rem;
}
.card {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 1.25rem;
  transition: border-color 0.15s ease, transform 0.15s ease;
}
.card:hover {
  border-color: #475569;
  transform: translateY(-2px);
}
.card h3 {
  font-size: 1.08rem;
  font-weight: 700;
  margin-bottom: 0.45rem;
  color: var(--text);
}
.card p {
  font-size: 0.89rem;
  color: var(--text-muted);
  margin-bottom: 0.85rem;
}

.table-wrap {
  overflow-x: auto;
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: 12px;
}
table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.9rem;
}
th, td {
  padding: 0.85rem 1rem;
  text-align: left;
  border-bottom: 1px solid var(--border);
}
th {
  background: rgba(30, 41, 59, 0.65);
  color: var(--text-muted);
  font-weight: 700;
  font-size: 0.8rem;
  text-transform: uppercase;
  letter-spacing: 0.04em;
}
tr:last-child td { border-bottom: none; }

/* Pros & Cons Grid */
.pros-cons {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(270px, 1fr));
  gap: 1.15rem;
  margin-top: 1rem;
}
.list-card {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 1.25rem;
}
.list-card h3 { font-size: 1.02rem; margin-bottom: 0.7rem; }
.list-card ul { padding-left: 1.2rem; color: var(--text-muted); font-size: 0.9rem; }
.list-card li { margin-bottom: 0.45rem; }

/* Digital Product Promo Box */
.product-banner {
  background: linear-gradient(135deg, #131c31 0%, #1e1b4b 100%);
  border: 1px solid rgba(99, 102, 241, 0.45);
  border-radius: var(--radius);
  padding: 1.75rem;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1.5rem;
  flex-wrap: wrap;
  margin: 2.5rem 0;
}
.product-banner-copy { max-width: 680px; }
.product-banner h3 {
  font-size: 1.35rem;
  font-weight: 800;
  margin-bottom: 0.4rem;
}
.product-banner p { color: #cbd5e1; font-size: 0.95rem; }
.price-strike {
  text-decoration: line-through;
  color: var(--text-muted);
  font-size: 0.9rem;
  margin-right: 0.4rem;
}

/* FAQ */
.faq-list {
  display: flex;
  flex-direction: column;
  gap: 0.85rem;
}
details.faq-item {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: 11px;
  padding: 1rem 1.2rem;
}
details.faq-item summary {
  font-weight: 700;
  cursor: pointer;
  color: var(--text);
}
details.faq-item p {
  margin-top: 0.65rem;
  color: var(--text-muted);
  font-size: 0.92rem;
}

/* Quick filter input */
.quick-search {
  width: 100%;
  max-width: 420px;
  background: var(--bg-elevated);
  color: var(--text);
  border: 1px solid var(--border);
  border-radius: 9px;
  padding: 0.62rem 0.95rem;
  font-size: 0.92rem;
  margin-bottom: 1.1rem;
}
.quick-search:focus {
  outline: 2px solid var(--accent);
  border-color: transparent;
}

/* Footer */
.site-footer {
  margin-top: auto;
  border-top: 1px solid var(--border);
  background: #080d1a;
  padding: 2.5rem 0;
  font-size: 0.86rem;
  color: var(--text-muted);
}
.footer-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1.5rem;
  margin-bottom: 1.5rem;
}
.footer-col h4 {
  color: var(--text);
  font-size: 0.9rem;
  margin-bottom: 0.65rem;
}
.footer-col ul { list-style: none; }
.footer-col li { margin-bottom: 0.4rem; }
.footer-col a { color: var(--text-muted); }
.footer-col a:hover { color: var(--text); }
"""


def build_calculator_js(data: dict[str, Any], monetization: dict[str, Any]) -> str:
    """Embed compact pricing & affiliate config into client-side interactive calculator."""
    payload = {
        "categories": data["categories"],
        "platforms": data["platforms"],
        "affiliates": monetization["affiliate_links"],
    }
    encoded = json.dumps(payload, separators=(",", ":"))
    return f"""/* MarginStack Live Interactive Fee & Margin Engine */
(function () {{
  const DATA = {encoded};

  function fmtMoney(n) {{
    return "$" + Math.round(n).toLocaleString("en-US");
  }}

  function fmtVal(val, unit) {{
    if (unit === "USD") return "$" + Number(val).toLocaleString("en-US");
    return Number(val).toLocaleString("en-US") + " " + unit;
  }}

  function calcPlatform(plat, cat, valA, valB) {{
    const mode = cat.mode;
    if (mode === "automation") {{
      const runs = Math.max(1, Number(valA));
      const steps = Math.max(2, Number(valB));
      const uType = plat.billing_unit || "make_ops";
      let units = runs * steps;
      let uLabel = "operations";
      if (uType === "zapier_tasks") {{
        units = runs * Math.max(1, steps - 1);
        uLabel = "tasks";
      }} else if (uType === "n8n_executions") {{
        units = runs;
        uLabel = "workflow runs";
      }}
      let best = null;
      for (const t of plat.tiers) {{
        const extra = Math.max(0, units - t.included_units);
        const overage = (extra / 1000.0) * t.overage_per_1k;
        const total = t.monthly_fee + overage;
        if (!best || total < best.totalMonthly) {{
          best = {{
            id: plat.id,
            name: plat.name,
            tierName: t.name,
            fixed: t.monthly_fee,
            platFee: overage,
            procFee: 0,
            totalMonthly: total,
            gross: 0,
            netMonthly: 0,
            effRate: 0,
            units: Math.round(units),
            unitLabel: uLabel,
            mode: mode
          }};
        }}
      }}
      return best;
    }}

    let gross = Number(valA);
    let tx = 1;
    if (mode === "subscribers") {{
      tx = Math.max(1, Number(valA));
      gross = tx * Math.max(1, Number(valB));
    }} else {{
      gross = Math.max(1, Number(valA));
      tx = Math.max(1, Math.round(gross / Math.max(1, Number(valB))));
    }}

    let best = null;
    for (const t of plat.tiers) {{
      const fixed = t.monthly_fee;
      const platFee = gross * (t.platform_pct / 100.0) + tx * t.platform_fixed;
      const procFee = gross * (t.processing_pct / 100.0) + tx * t.processing_fixed;
      const total = fixed + platFee + procFee;
      if (!best || total < best.totalMonthly) {{
        best = {{
          id: plat.id,
          name: plat.name,
          tierName: t.name,
          fixed: fixed,
          platFee: platFee,
          procFee: procFee,
          totalMonthly: total,
          gross: gross,
          netMonthly: Math.max(0, gross - total),
          effRate: gross > 0 ? (total / gross) * 100 : 0,
          tx: tx,
          mode: mode
        }};
      }}
    }}
    return best;
  }}

  function initCalculator(root) {{
    let activeCatId = root.dataset.category || DATA.categories[0].id;
    const focusIds = (root.dataset.platforms || "").split(",").filter(Boolean);
    const primaryFocus = root.dataset.focus || "";
    let periodMult = 12; // Default to Annual view to highlight true 1-year savings!

    const sliderA = root.querySelector("[data-slider='a']");
    const sliderB = root.querySelector("[data-slider='b']");
    const labelA = root.querySelector("[data-label='a']");
    const labelB = root.querySelector("[data-label='b']");
    const valDispA = root.querySelector("[data-val='a']");
    const valDispB = root.querySelector("[data-val='b']");
    const summaryEl = root.querySelector("[data-summary]");
    const winnerBox = root.querySelector("[data-winner]");
    const listEl = root.querySelector("[data-results]");
    const shareBtn = root.querySelector("[data-share]");

    const params = new URLSearchParams(window.location.search);
    if (params.get("cat") && DATA.categories.some(c => c.id === params.get("cat")) && root.dataset.allowCatSwitch === "true") {{
      activeCatId = params.get("cat");
    }}

    function getCat() {{
      return DATA.categories.find(c => c.id === activeCatId) || DATA.categories[0];
    }}

    function syncCategoryControls(useUrlParams) {{
      const cat = getCat();
      labelA.textContent = cat.input_a.label;
      sliderA.min = cat.input_a.min;
      sliderA.max = cat.input_a.max;
      sliderA.step = cat.input_a.step;
      sliderA.value = (useUrlParams && params.get("a")) ? params.get("a") : (root.dataset.initA || cat.input_a.default);

      labelB.textContent = cat.input_b.label;
      sliderB.min = cat.input_b.min;
      sliderB.max = cat.input_b.max;
      sliderB.step = cat.input_b.step;
      sliderB.value = (useUrlParams && params.get("b")) ? params.get("b") : (root.dataset.initB || cat.input_b.default);

      root.querySelectorAll("[data-cat-tab]").forEach(btn => {{
        btn.classList.toggle("active", btn.dataset.catTab === activeCatId);
      }});
    }}

    function render() {{
      const cat = getCat();
      const a = Number(sliderA.value);
      const b = Number(sliderB.value);
      valDispA.textContent = fmtVal(a, cat.input_a.unit);
      valDispB.textContent = fmtVal(b, cat.input_b.unit);

      let pool = DATA.platforms.filter(p => p.category === cat.id);
      if (focusIds.length >= 2) {{
        pool = pool.filter(p => focusIds.includes(p.id));
      }}

      const results = pool.map(p => calcPlatform(p, cat, a, b));
      results.sort((x, y) => x.totalMonthly - y.totalMonthly);

      const best = results[0];
      const worst = results[results.length - 1];
      const maxCost = Math.max(...results.map(r => r.totalMonthly), 1);
      const pSuffix = periodMult === 1 ? "/mo" : (periodMult === 12 ? "/yr" : "/3 yrs");

      if (cat.mode === "subscribers") {{
        summaryEl.textContent = `Modeling ${{a.toLocaleString()}} paid subscribers × $${{b}}/mo = ${{fmtMoney(a * b)}}/mo gross (${{fmtMoney(a * b * 12)}}/yr)`;
      }} else if (cat.mode === "automation") {{
        summaryEl.textContent = `Modeling ${{a.toLocaleString()}} monthly workflow runs × ${{b}} steps per flow`;
      }} else {{
        const tx = Math.max(1, Math.round(a / Math.max(1, b)));
        summaryEl.textContent = `Modeling ${{fmtMoney(a)}}/mo gross across ~${{tx.toLocaleString()}} transactions/mo (${{fmtMoney(a * 12)}}/yr)`;
      }}

      if (best && worst && results.length >= 2) {{
        const refTarget = primaryFocus ? (results.find(r => r.id === primaryFocus) || worst) : worst;
        const compareTarget = (refTarget.id === best.id && results.length > 1) ? results[1] : refTarget;
        const diff = Math.abs(compareTarget.totalMonthly - best.totalMonthly) * periodMult;
        const aff = DATA.affiliates[best.id] || {{ url: "#" }};
        if (best.id === primaryFocus) {{
          winnerBox.innerHTML = `
            <div class="winner-text">
              <h3>${{best.name}} is the lowest-cost choice here (${{fmtMoney(best.totalMonthly * periodMult)}}${{pSuffix}} in total fees)</h3>
              <p>Saves <strong>${{fmtMoney(diff)}}${{pSuffix}}</strong> compared to ${{compareTarget.name}} at this volume.</p>
            </div>
            <a class="btn-primary" href="${{aff.url}}" target="_blank" rel="nofollow sponsored noopener">Try ${{best.name}} &rarr;</a>
          `;
        }} else {{
          winnerBox.innerHTML = `
            <div class="winner-text">
              <h3>Switch to ${{best.name}} &amp; keep ${{fmtMoney(diff)}}${{pSuffix}} more</h3>
              <p>${{best.name}} (${{best.tierName}}) costs <strong>${{fmtMoney(best.totalMonthly * periodMult)}}${{pSuffix}}</strong> vs ${{compareTarget.name}}'s <strong>${{fmtMoney(compareTarget.totalMonthly * periodMult)}}${{pSuffix}}</strong>.</p>
            </div>
            <a class="btn-primary" href="${{aff.url}}" target="_blank" rel="nofollow sponsored noopener">Save ${{fmtMoney(diff)}}${{pSuffix}} with ${{best.name}} &rarr;</a>
          `;
        }}
      }}

      listEl.innerHTML = results.map((r, idx) => {{
        const isBest = idx === 0;
        const isFocus = r.id === primaryFocus;
        const aff = DATA.affiliates[r.id] || {{ url: "#", badge: "" }};
        const scaledCost = r.totalMonthly * periodMult;
        const extraVsBest = (r.totalMonthly - best.totalMonthly) * periodMult;
        const widthPct = Math.max(5, Math.min(100, Math.round((r.totalMonthly / maxCost) * 100)));

        let breakdown = "";
        if (r.mode === "automation") {{
          breakdown = `${{r.units.toLocaleString()}} ${{r.unitLabel}}/mo &bull; Plan base: ${{fmtMoney(r.fixed)}}/mo + Overage: ${{fmtMoney(r.platFee)}}/mo`;
        }} else {{
          breakdown = `Net take-home: <strong>${{fmtMoney(r.netMonthly * periodMult)}}${{pSuffix}}</strong> &bull; Effective cut: <strong>${{r.effRate.toFixed(1)}}%</strong> (Plan ${{fmtMoney(r.fixed)}}/mo + Platform ${{fmtMoney(r.platFee)}}/mo + Card ${{fmtMoney(r.procFee)}}/mo)`;
        }}

        const deltaHtml = isBest
          ? `<span class="cost-save">&#10003; Lowest Total Cost</span>`
          : `<span class="cost-lose">+${{fmtMoney(extraVsBest)}}${{pSuffix}} more than ${{best.name}}</span>`;

        return `
          <div class="result-row ${{isBest ? "is-best" : ""}} ${{isFocus ? "is-focus" : ""}}">
            <div>
              <div class="plat-title">
                <span>#${{idx + 1}} ${{r.name}}</span>
                ${{isBest ? '<span class="best-tag">Best Margin</span>' : ''}}
                <span class="tier-tag">${{r.tierName}}</span>
              </div>
              <div class="fee-sub">${{breakdown}}</div>
            </div>
            <div class="cost-meter-wrap">
              <div class="cost-numbers">
                <span class="cost-main">${{fmtMoney(scaledCost)}}${{pSuffix}} fees</span>
                ${{deltaHtml}}
              </div>
              <div class="bar-track">
                <div class="bar-fill ${{isBest ? "" : (idx === results.length - 1 ? "expensive" : "")}}" style="width:${{widthPct}}%"></div>
              </div>
            </div>
            <div class="row-actions">
              <a class="${{isBest ? "btn-primary" : "btn-secondary"}}" href="${{aff.url}}" target="_blank" rel="nofollow sponsored noopener">
                Visit ${{r.name}} &nearr;
              </a>
              <a class="btn-secondary" href="/calculators/${{r.id}}-fee-calculator/">Details</a>
            </div>
          </div>
        `;
      }}).join("");
    }}

    root.querySelectorAll("[data-cat-tab]").forEach(btn => {{
      btn.addEventListener("click", () => {{
        activeCatId = btn.dataset.catTab;
        delete root.dataset.initA;
        delete root.dataset.initB;
        syncCategoryControls(false);
        render();
      }});
    }});

    root.querySelectorAll("[data-period]").forEach(btn => {{
      btn.addEventListener("click", () => {{
        periodMult = Number(btn.dataset.period);
        root.querySelectorAll("[data-period]").forEach(b => b.classList.toggle("active", b === btn));
        render();
      }});
    }});

    sliderA.addEventListener("input", render);
    sliderB.addEventListener("input", render);

    if (shareBtn) {{
      shareBtn.addEventListener("click", () => {{
        const url = new URL(window.location.href);
        url.searchParams.set("cat", activeCatId);
        url.searchParams.set("a", sliderA.value);
        url.searchParams.set("b", sliderB.value);
        window.history.replaceState({{}}, "", url.toString());
        if (navigator.clipboard) {{
          navigator.clipboard.writeText(url.toString());
        }}
        const orig = shareBtn.textContent;
        shareBtn.textContent = "Copied Scenario Link!";
        setTimeout(() => {{ shareBtn.textContent = orig; }}, 2000);
      }});
    }}

    syncCategoryControls(true);
    render();
  }}

  document.addEventListener("DOMContentLoaded", () => {{
    document.querySelectorAll("[data-marginstack-calc]").forEach(initCalculator);

    const searchInput = document.querySelector("[data-quick-filter]");
    if (searchInput) {{
      searchInput.addEventListener("input", () => {{
        const q = searchInput.value.trim().toLowerCase();
        document.querySelectorAll("[data-filter-item]").forEach(el => {{
          const hay = (el.dataset.filterItem || "").toLowerCase();
          el.style.display = (!q || hay.includes(q)) ? "" : "none";
        }});
      }});
    }}
  }});
}})();
"""
