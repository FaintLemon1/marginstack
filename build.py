#!/usr/bin/env python3
"""MarginStack Programmatic SEO Static Site Generator.

Zero external dependencies (Python 3 standard library only).
Builds 215+ interactive SEO calculator pages, structured JSON-LD, sitemap.xml,
robots.txt, and llms.txt into ./dist in under 1 second.
"""

from __future__ import annotations
import html
import itertools
import json
from datetime import date
from pathlib import Path
from typing import Any

from src.assets_gen import FAVICON_SVG, STYLES_CSS, build_calculator_js
from src.pricing_math import (
    calculate_platform_cost,
    find_breakeven_summary,
    rank_category_platforms,
)

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"


def esc(text: Any) -> str:
    return html.escape(str(text), quote=True)


def fmt_usd(amount: float) -> str:
    return f"${amount:,.0f}"


def write_text(rel_path: str, content: str) -> None:
    target = DIST / rel_path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")


def render_analytics_and_ads(monetization: dict[str, Any]) -> str:
    analytics = monetization.get("analytics", {})
    snippets: list[str] = []
    gsc = analytics.get("google_site_verification", "").strip()
    if gsc:
        snippets.append(f'<meta name="google-site-verification" content="{esc(gsc)}">')
    bing = analytics.get("bing_site_verification", "").strip()
    if bing:
        snippets.append(f'<meta name="msvalidate.01" content="{esc(bing)}">')
    ga_id = analytics.get("google_analytics_id", "").strip()
    if ga_id:
        snippets.append(
            f'<script async src="https://www.googletagmanager.com/gtag/js?id={esc(ga_id)}"></script>'
            f"<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}"
            f"gtag('js',new Date());gtag('config','{esc(ga_id)}');</script>"
        )
    plausible = analytics.get("plausible_domain", "").strip()
    if plausible:
        snippets.append(
            f'<script defer data-domain="{esc(plausible)}" src="https://plausible.io/js/script.js"></script>'
        )
    adsense = analytics.get("google_adsense_client_id", "").strip()
    if adsense:
        snippets.append(
            f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={esc(adsense)}" crossorigin="anonymous"></script>'
        )
    return "\n  ".join(snippets)


def render_product_banner(monetization: dict[str, Any]) -> str:
    dp = monetization.get("digital_product", {})
    if not dp.get("enabled", True):
        return ""
    checkout = dp.get("gumroad_url_override", "").strip() or dp.get("checkout_url", "/digital-product/")
    is_ext = checkout.startswith("http")
    rel_attr = ' target="_blank" rel="noopener"' if is_ext else ""
    return f"""
    <section class="product-banner">
      <div class="product-banner-copy">
        <span class="badge-pill">Instant Digital Download &bull; Spreadsheet + Playbook</span>
        <h3>{esc(dp.get("title", "2027 Creator & Indie SaaS Margin OS"))}</h3>
        <p>{esc(dp.get("subtitle", ""))}</p>
      </div>
      <div>
        <div style="margin-bottom:0.45rem;text-align:right;">
          <span class="price-strike">{esc(dp.get("original_price_display", "$49"))}</span>
          <strong style="font-size:1.35rem;color:#34d399;">{esc(dp.get("price_display", "$19"))}</strong>
        </div>
        <a class="btn-primary" href="{esc(checkout)}"{rel_attr}>{esc(dp.get("cta_label", "Get the 2027 Margin OS →"))}</a>
      </div>
    </section>
    """


def render_calc_widget(
    categories: list[dict[str, Any]],
    active_cat: dict[str, Any],
    *,
    allow_cat_switch: bool = False,
    platforms_filter: list[str] | None = None,
    focus_platform_id: str = "",
    init_a: float | int | None = None,
    init_b: float | int | None = None,
) -> str:
    tabs_html = ""
    if allow_cat_switch:
        btns = []
        for c in categories:
            cls = "cat-tab active" if c["id"] == active_cat["id"] else "cat-tab"
            btns.append(f'<button type="button" class="{cls}" data-cat-tab="{esc(c["id"])}">{esc(c["short_name"])}</button>')
        tabs_html = f'<div class="cat-tabs">{"".join(btns)}</div>'

    val_a = init_a if init_a is not None else active_cat["input_a"]["default"]
    val_b = init_b if init_b is not None else active_cat["input_b"]["default"]
    plats_attr = ",".join(platforms_filter) if platforms_filter else ""
    init_a_attr = f' data-init-a="{esc(val_a)}"' if init_a is not None else ""
    init_b_attr = f' data-init-b="{esc(val_b)}"' if init_b is not None else ""

    return f"""
    <div class="calc-shell"
         data-marginstack-calc
         data-category="{esc(active_cat["id"])}"
         data-allow-cat-switch="{"true" if allow_cat_switch else "false"}"
         data-platforms="{esc(plats_attr)}"
         data-focus="{esc(focus_platform_id)}"{init_a_attr}{init_b_attr}>
      {tabs_html}
      <div class="controls-grid">
        <div class="control-box">
          <div class="control-header">
            <label class="control-label" data-label="a" for="slider-a">{esc(active_cat["input_a"]["label"])}</label>
            <span class="control-val" data-val="a">{esc(val_a)}</span>
          </div>
          <input id="slider-a" type="range" data-slider="a"
                 min="{esc(active_cat["input_a"]["min"])}"
                 max="{esc(active_cat["input_a"]["max"])}"
                 step="{esc(active_cat["input_a"]["step"])}"
                 value="{esc(val_a)}">
        </div>
        <div class="control-box">
          <div class="control-header">
            <label class="control-label" data-label="b" for="slider-b">{esc(active_cat["input_b"]["label"])}</label>
            <span class="control-val" data-val="b">{esc(val_b)}</span>
          </div>
          <input id="slider-b" type="range" data-slider="b"
                 min="{esc(active_cat["input_b"]["min"])}"
                 max="{esc(active_cat["input_b"]["max"])}"
                 step="{esc(active_cat["input_b"]["step"])}"
                 value="{esc(val_b)}">
        </div>
      </div>

      <div class="control-toolbar">
        <span data-summary>Adjust sliders to calculate real-time platform fees &amp; net take-home pay.</span>
        <div style="display:flex;gap:0.6rem;align-items:center;flex-wrap:wrap;">
          <div class="period-toggle" role="group" aria-label="Billing horizon">
            <button type="button" class="period-btn" data-period="1">Monthly</button>
            <button type="button" class="period-btn active" data-period="12">1-Year Impact</button>
            <button type="button" class="period-btn" data-period="36">3-Year Impact</button>
          </div>
          <button type="button" class="share-btn" data-share>Share Scenario Link</button>
        </div>
      </div>

      <div class="winner-callout" data-winner></div>
      <div class="results-list" data-results></div>
    </div>
    """


def render_faq_section(faqs: list[tuple[str, str]]) -> tuple[str, dict[str, Any]]:
    items_html = []
    schema_entities = []
    for idx, (q, a) in enumerate(faqs):
        open_attr = " open" if idx == 0 else ""
        items_html.append(
            f'<details class="faq-item"{open_attr}><summary>{esc(q)}</summary><p>{esc(a)}</p></details>'
        )
        schema_entities.append(
            {
                "@type": "Question",
                "name": q,
                "acceptedAnswer": {"@type": "Answer", "text": a},
            }
        )
    html_block = f"""
    <section class="section">
      <h2>Frequently Asked Questions</h2>
      <div class="faq-list">{"".join(items_html)}</div>
    </section>
    """
    schema = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": schema_entities,
    }
    return html_block, schema


def render_layout(
    *,
    title: str,
    description: str,
    canonical_path: str,
    body_html: str,
    categories: list[dict[str, Any]],
    monetization: dict[str, Any],
    schemas: list[dict[str, Any]] | None = None,
) -> str:
    brand = monetization["brand"]
    domain = brand["domain"].rstrip("/")
    canonical_url = f"{domain}{canonical_path}"
    year = brand.get("year", 2027)

    schema_tags = ""
    if schemas:
        schema_tags = "\n  ".join(
            f'<script type="application/ld+json">{json.dumps(s, separators=(",", ":"))}</script>'
            for s in schemas
        )

    cat_nav = "".join(
        f'<a href="/category/{esc(c["id"])}/">{esc(c["short_name"])}</a>' for c in categories[:5]
    )
    cat_footer = "".join(
        f'<li><a href="/category/{esc(c["id"])}/">{esc(c["name"])}</a></li>' for c in categories
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(description)}">
  <link rel="canonical" href="{esc(canonical_url)}">
  <link rel="icon" type="image/svg+xml" href="/favicon.svg">
  <meta property="og:type" content="website">
  <meta property="og:title" content="{esc(title)}">
  <meta property="og:description" content="{esc(description)}">
  <meta property="og:url" content="{esc(canonical_url)}">
  <meta property="og:site_name" content="{esc(brand["name"])}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{esc(title)}">
  <meta name="twitter:description" content="{esc(description)}">
  <link rel="stylesheet" href="/assets/styles.css">
  {render_analytics_and_ads(monetization)}
  {schema_tags}
</head>
<body>
  <div class="disclosure-bar">
    Reader-supported &amp; transparent: Some links on {esc(brand["name"])} are partner links that may earn a referral commission at zero extra cost to you. <a href="/affiliate-disclosure/">Full disclosure</a>.
  </div>
  <header class="site-header">
    <div class="container nav-inner">
      <a class="brand" href="/">
        <span class="brand-dot"></span>
        <span>{esc(brand["name"])}</span>
      </a>
      <nav class="nav-links" aria-label="Main navigation">
        {cat_nav}
        <a href="/category/freelance/">Freelance</a>
        <a class="nav-cta" href="/digital-product/">2027 Margin OS ($19)</a>
      </nav>
    </div>
  </header>

  <main class="container">
    {body_html}
  </main>

  <footer class="site-footer">
    <div class="container">
      <div class="footer-grid">
        <div class="footer-col">
          <h4>{esc(brand["name"])} ({esc(year)})</h4>
          <p>Free interactive fee, payout, and break-even calculators for newsletter operators, digital product sellers, course creators, and indie SaaS founders.</p>
        </div>
        <div class="footer-col">
          <h4>Calculator Hubs</h4>
          <ul>{cat_footer}</ul>
        </div>
        <div class="footer-col">
          <h4>Popular Comparisons</h4>
          <ul>
            <li><a href="/compare/substack-vs-beehiiv-calculator/">Substack vs Beehiiv Calculator</a></li>
            <li><a href="/compare/gumroad-vs-payhip-calculator/">Gumroad vs Payhip Calculator</a></li>
            <li><a href="/compare/patreon-vs-skool-calculator/">Patreon vs Skool Calculator</a></li>
            <li><a href="/compare/zapier-vs-make-calculator/">Zapier vs Make Cost Calculator</a></li>
            <li><a href="/compare/fiverr-vs-contra-calculator/">Fiverr vs Contra Fee Calculator</a></li>
          </ul>
        </div>
        <div class="footer-col">
          <h4>Resources &amp; Legal</h4>
          <ul>
            <li><a href="/digital-product/">2027 Creator Margin OS ($19)</a></li>
            <li><a href="/about/">Methodology &amp; Verification</a></li>
            <li><a href="/affiliate-disclosure/">Affiliate Disclosure</a></li>
            <li><a href="/privacy/">Privacy Policy</a></li>
            <li><a href="/terms/">Terms of Use</a></li>
            <li><a href="/llms.txt">AI / LLMs Pricing Index</a></li>
          </ul>
        </div>
      </div>
      <div style="border-top:1px solid var(--border);padding-top:1.1rem;display:flex;justify-content:space-between;flex-wrap:wrap;gap:0.5rem;">
        <span>&copy; {esc(year)} {esc(brand["name"])}. All fee calculations are estimates based on published pricing tiers.</span>
        <span>Built for creators &amp; indie founders worldwide.</span>
      </div>
    </div>
  </footer>
  <script src="/assets/calculator.js" defer></script>
</body>
</html>
"""


def main() -> None:
    data = json.loads((ROOT / "data" / "platforms.json").read_text(encoding="utf-8"))
    monetization = json.loads((ROOT / "config" / "monetization.json").read_text(encoding="utf-8"))
    categories: list[dict[str, Any]] = data["categories"]
    platforms: list[dict[str, Any]] = data["platforms"]
    cat_map = {c["id"]: c for c in categories}
    plat_by_cat: dict[str, list[dict[str, Any]]] = {c["id"]: [] for c in categories}
    for p in platforms:
        plat_by_cat[p["category"]].append(p)

    year = monetization["brand"].get("year", 2027)
    domain = monetization["brand"]["domain"].rstrip("/")
    today_iso = date.today().isoformat()
    sitemap_paths: list[str] = []

    def register_page(rel_html: str, url_path: str, content: str) -> None:
        write_text(rel_html, content)
        sitemap_paths.append(url_path)

    # 1. Static Assets & Cloudflare Headers
    write_text("favicon.svg", FAVICON_SVG)
    write_text("assets/styles.css", STYLES_CSS)
    write_text("assets/calculator.js", build_calculator_js(data, monetization))
    write_text(
        "_headers",
        "/*\n"
        "  X-Content-Type-Options: nosniff\n"
        "  X-Frame-Options: DENY\n"
        "  Referrer-Policy: strict-origin-when-cross-origin\n"
        "/assets/*\n"
        "  Cache-Control: public, max-age=31536000, immutable\n",
    )

    # Sample Free Audit CSV on site so /digital-product/ has a live preview asset
    sample_csv_rows = ["Category,Platform,Recommended Tier,Default Scenario Monthly Cost ($),Annual Cost ($)"]
    for cat in categories:
        ranked = rank_category_platforms(plat_by_cat[cat["id"]], cat, cat["input_a"]["default"], cat["input_b"]["default"])
        for r in ranked:
            sample_csv_rows.append(
                f"{cat['name']},{r['platform_name']},{r['tier_name']},{r['total_monthly_cost']:.2f},{r['total_annual_cost']:.2f}"
            )
    write_text("downloads/free-fee-audit-sample-2027.csv", "\n".join(sample_csv_rows) + "\n")

    # Precompute all canonical A vs B pairs per category
    pairs_by_cat: dict[str, list[tuple[dict[str, Any], dict[str, Any]]]] = {}
    all_pairs: list[tuple[dict[str, Any], dict[str, Any], dict[str, Any]]] = []
    for cat in categories:
        c_plats = plat_by_cat[cat["id"]]
        cat_pairs = list(itertools.combinations(c_plats, 2))
        pairs_by_cat[cat["id"]] = cat_pairs
        for pa, pb in cat_pairs:
            all_pairs.append((cat, pa, pb))

    # 2. Build Homepage (/)
    spotlight_matchups = [
        ("newsletters", "substack", "beehiiv"),
        ("digital-products", "gumroad", "payhip"),
        ("courses-communities", "patreon", "skool"),
        ("automation-ai", "zapier", "make"),
        ("ecommerce-web", "shopify", "woocommerce-hostinger"),
        ("freelance", "fiverr", "contra"),
    ]
    plat_lookup = {p["id"]: p for p in platforms}
    spotlight_cards = []
    for cid, pid1, pid2 in spotlight_matchups:
        cat = cat_map[cid]
        p1, p2 = plat_lookup[pid1], plat_lookup[pid2]
        r1 = calculate_platform_cost(p1, cat, cat["input_a"]["default"], cat["input_b"]["default"])
        r2 = calculate_platform_cost(p2, cat, cat["input_a"]["default"], cat["input_b"]["default"])
        savings_yr = abs(r1["total_annual_cost"] - r2["total_annual_cost"])
        winner_name = p1["name"] if r1["total_annual_cost"] < r2["total_annual_cost"] else p2["name"]
        slug = f"{pid1}-vs-{pid2}-calculator"
        spotlight_cards.append(f"""
        <a class="card" href="/compare/{esc(slug)}/">
          <span class="badge-pill">Save {fmt_usd(savings_yr)}/yr</span>
          <h3>{esc(p1["name"])} vs {esc(p2["name"])}</h3>
          <p>At default {esc(cat["short_name"].lower())} volume, {esc(p1["name"])} costs <strong>{fmt_usd(r1["total_annual_cost"])}/yr</strong> vs {esc(p2["name"])}'s <strong>{fmt_usd(r2["total_annual_cost"])}/yr</strong>. {esc(winner_name)} wins.</p>
          <span style="font-size:0.85rem;font-weight:700;color:#34d399;">Run {esc(p1["name"])} vs {esc(p2["name"])} Calculator &rarr;</span>
        </a>
        """)

    directory_items = []
    for p in platforms:
        c = cat_map[p["category"]]
        res = calculate_platform_cost(p, c, c["input_a"]["default"], c["input_b"]["default"])
        filter_key = f"{p['name']} {c['name']} fee calculator"
        directory_items.append(f"""
        <a class="card" href="/calculators/{esc(p["id"])}-fee-calculator/" data-filter-item="{esc(filter_key)}">
          <h3>{esc(p["name"])} Fee Calculator</h3>
          <p>{esc(p["summary"])}</p>
          <span style="font-size:0.83rem;color:#38bdf8;font-weight:600;">Typical cost: {fmt_usd(res["total_monthly_cost"])}/mo ({esc(res["tier_name"])}) &rarr;</span>
        </a>
        """)

    home_faqs = [
        (
            "How do percentage platform fees compare against flat monthly SaaS plans?",
            "Percentage fees (like Substack's 10%, Gumroad's 10% + $0.50, Patreon's 8%, or Fiverr's 20%) feel free at $0 revenue, but once you pass $500-$1,500/month they rapidly cost 3x to 10x more per year than flat-fee platforms like Beehiiv, Skool, Payhip, or Thinkific.",
        ),
        (
            "Do 0% platform fee tools still charge credit card processing fees?",
            "Yes. Even when a platform charges 0% platform transaction fees, standard payment processors like Stripe or PayPal typically charge 2.9% + $0.30 per transaction. Every calculator on MarginStack includes both platform fees and card processing fees so you see your true net payout.",
        ),
        (
            "Why do Zapier, Make.com, and n8n Cloud vary so dramatically in monthly cost?",
            "Zapier bills per individual action step, Make.com bills per module operation with 10,000+ ops included on low tiers, and n8n Cloud bills per complete workflow execution regardless of whether your workflow runs 3 steps or 40 steps.",
        ),
    ]
    home_faq_html, home_faq_schema = render_faq_section(home_faqs)

    cat_hub_cards = []
    for c in categories:
        count_p = len(plat_by_cat[c["id"]])
        count_vs = len(pairs_by_cat[c["id"]])
        cat_hub_cards.append(f"""
        <a class="card" href="/category/{esc(c["id"])}/">
          <h3>{esc(c["name"])}</h3>
          <p>{esc(c["description"])}</p>
          <span style="font-size:0.83rem;font-weight:700;color:#34d399;">{count_p} platforms &bull; {count_vs} head-to-head calculators &rarr;</span>
        </a>
        """)

    home_body = f"""
    <section class="hero">
      <span class="badge-pill">Updated for {year} Pricing Tiers &bull; 100% Free &amp; Instant</span>
      <h1>Creator &amp; SaaS Fee Calculators: Stop Losing 10%&ndash;20% of Your Revenue</h1>
      <p class="subtitle">Model exact platform cuts, Stripe processing fees, and flat-tier break-even points across 29 creator, e-commerce, freelance, and automation platforms in real time.</p>
    </section>

    {render_calc_widget(categories, categories[0], allow_cat_switch=True)}

    <section class="section">
      <h2>Biggest {year} Platform Fee Traps (Real Math)</h2>
      <p class="section-lead">Click any head-to-head comparison below to drag the sliders for your exact subscriber count, sales volume, or workflow runs.</p>
      <div class="card-grid">{"".join(spotlight_cards)}</div>
    </section>

    {render_product_banner(monetization)}

    <section class="section">
      <h2>Explore by Category Hub</h2>
      <div class="card-grid">{"".join(cat_hub_cards)}</div>
    </section>

    <section class="section">
      <h2>All 29 Platform Fee &amp; Payout Calculators</h2>
      <input type="search" class="quick-search" data-quick-filter placeholder="Filter platforms (e.g., Gumroad, Substack, Skool, Zapier, Shopify)...">
      <div class="card-grid">{"".join(directory_items)}</div>
    </section>

    {home_faq_html}
    """

    website_schema = {
        "@context": "https://schema.org",
        "@type": "WebSite",
        "name": monetization["brand"]["name"],
        "url": domain + "/",
        "description": monetization["brand"]["tagline"],
    }
    register_page(
        "index.html",
        "/",
        render_layout(
            title=f"MarginStack ({year}) — Creator, Payment & SaaS Fee Calculators",
            description="Compare real platform fees, Stripe processing costs, and annual savings across Substack, Beehiiv, Gumroad, Lemon Squeezy, Skool, Patreon, Shopify, and Zapier.",
            canonical_path="/",
            body_html=home_body,
            categories=categories,
            monetization=monetization,
            schemas=[website_schema, home_faq_schema],
        ),
    )

    # 3. Build Category Hub Pages (/category/<id>/)
    for cat in categories:
        c_plats = plat_by_cat[cat["id"]]
        ranked_default = rank_category_platforms(c_plats, cat, cat["input_a"]["default"], cat["input_b"]["default"])
        best_default = ranked_default[0]
        worst_default = ranked_default[-1]

        # Milestone matrix table
        ms_headers = "".join(f"<th>{esc(m['label'])}</th>" for m in cat["milestones"])
        ms_rows = []
        for p in c_plats:
            cells = []
            for m in cat["milestones"]:
                r = calculate_platform_cost(p, cat, m["a"], m["b"])
                cells.append(f"<td><strong>{fmt_usd(r['total_monthly_cost'])}/mo</strong><br><span style='font-size:0.78rem;color:var(--text-muted);'>{fmt_usd(r['total_annual_cost'])}/yr</span></td>")
            ms_rows.append(
                f"<tr><td><a href='/calculators/{esc(p['id'])}-fee-calculator/'><strong>{esc(p['name'])}</strong></a></td>{''.join(cells)}</tr>"
            )

        vs_links = []
        for pa, pb in pairs_by_cat[cat["id"]]:
            ra = calculate_platform_cost(pa, cat, cat["input_a"]["default"], cat["input_b"]["default"])
            rb = calculate_platform_cost(pb, cat, cat["input_a"]["default"], cat["input_b"]["default"])
            diff_yr = abs(ra["total_annual_cost"] - rb["total_annual_cost"])
            win = pa["name"] if ra["total_annual_cost"] <= rb["total_annual_cost"] else pb["name"]
            vs_links.append(f"""
            <a class="card" href="/compare/{esc(pa['id'])}-vs-{esc(pb['id'])}-calculator/">
              <h3>{esc(pa['name'])} vs {esc(pb['name'])}</h3>
              <p>Winner at benchmark volume: <strong>{esc(win)}</strong> (saves {fmt_usd(diff_yr)}/yr).</p>
              <span style="font-size:0.84rem;color:#34d399;font-weight:700;">Compare {esc(pa['name'])} vs {esc(pb['name'])} &rarr;</span>
            </a>
            """)

        plat_cards = []
        for p in c_plats:
            plat_cards.append(f"""
            <a class="card" href="/calculators/{esc(p['id'])}-fee-calculator/">
              <h3>{esc(p['name'])} Fee Calculator</h3>
              <p>{esc(p['summary'])}</p>
              <span style="font-size:0.84rem;color:#38bdf8;font-weight:600;">Best for: {esc(p['best_for'])} &rarr;</span>
            </a>
            """)

        cat_faqs = [
            (
                f"Which {cat['name'].lower()} tool has the lowest fees in {year}?",
                f"At benchmark volume, {best_default['platform_name']} ({best_default['tier_name']}) has the lowest total cost at {fmt_usd(best_default['total_monthly_cost'])}/mo ({fmt_usd(best_default['total_annual_cost'])}/yr), saving {fmt_usd(worst_default['total_annual_cost'] - best_default['total_annual_cost'])}/yr compared to {worst_default['platform_name']}.",
            ),
            (
                f"How do I calculate when to upgrade tiers in {cat['name'].lower()}?",
                "Use the interactive sliders above: MarginStack automatically evaluates every published tier for each platform and selects whichever plan produces the lowest combined monthly subscription + transaction fee at your exact volume.",
            ),
        ]
        cat_faq_html, cat_faq_schema = render_faq_section(cat_faqs)

        cat_body = f"""
        <section class="hero">
          <div class="breadcrumbs"><a href="/">Home</a> <span>/</span> <span>{esc(cat["name"])}</span></div>
          <span class="badge-pill">{len(c_plats)} Platforms Compared &bull; {year} Fee Matrix</span>
          <h1>{esc(cat["name"])} Fee &amp; Cost Calculator ({year})</h1>
          <p class="subtitle">{esc(cat["description"])}</p>
        </section>

        {render_calc_widget(categories, cat)}

        <section class="section">
          <h2>{esc(cat["name"])} Cost Benchmark Across Growth Milestones</h2>
          <p class="section-lead">Total monthly and annual fees (including subscription plan + platform percentage + payment processing) across four common milestones.</p>
          <div class="table-wrap">
            <table>
              <thead><tr><th>Platform</th>{ms_headers}</tr></thead>
              <tbody>{"".join(ms_rows)}</tbody>
            </table>
          </div>
        </section>

        <section class="section">
          <h2>Head-to-Head {esc(cat["short_name"])} Comparisons</h2>
          <div class="card-grid">{"".join(vs_links)}</div>
        </section>

        <section class="section">
          <h2>Individual Platform Fee Calculators</h2>
          <div class="card-grid">{"".join(plat_cards)}</div>
        </section>

        {render_product_banner(monetization)}
        {cat_faq_html}
        """

        url_path = f"/category/{cat['id']}/"
        register_page(
            f"category/{cat['id']}/index.html",
            url_path,
            render_layout(
                title=f"{cat['name']} Fee & Pricing Calculator ({year}) — Compare All {len(c_plats)} Options",
                description=f"Interactive {year} {cat['name'].lower()} fee calculator. Compare {', '.join(p['name'] for p in c_plats[:4])} side-by-side and find your lowest-cost tier.",
                canonical_path=url_path,
                body_html=cat_body,
                categories=categories,
                monetization=monetization,
                schemas=[cat_faq_schema],
            ),
        )

    # 4. Build Single-Platform Fee Calculator Pages (/calculators/<id>-fee-calculator/)
    for p in platforms:
        cat = cat_map[p["category"]]
        c_plats = plat_by_cat[cat["id"]]
        def_res = calculate_platform_cost(p, cat, cat["input_a"]["default"], cat["input_b"]["default"])
        ranked = rank_category_platforms(c_plats, cat, cat["input_a"]["default"], cat["input_b"]["default"])
        cheapest = ranked[0]
        aff_p = monetization["affiliate_links"].get(p["id"], {"url": "#"})

        # Tier breakdown table
        if cat["mode"] == "automation":
            tier_head = "<tr><th>Plan Tier</th><th>Monthly Base</th><th>Included Volume</th><th>Overage Rate</th></tr>"
            tier_rows = "".join(
                f"<tr><td><strong>{esc(t['name'])}</strong></td><td>{fmt_usd(t['monthly_fee'])}/mo</td>"
                f"<td>{int(t['included_units']):,} units/mo</td><td>${t['overage_per_1k']:.2f} per 1k extra</td></tr>"
                for t in p["tiers"]
            )
        else:
            tier_head = "<tr><th>Plan Tier</th><th>Monthly Subscription</th><th>Platform Cut</th><th>Card Processing</th></tr>"
            t_rows_list = []
            for t in p["tiers"]:
                pf_extra = f" + ${t['platform_fixed']:.2f}" if t["platform_fixed"] > 0 else ""
                proc_txt = (
                    f"{t['processing_pct']:.1f}% + ${t['processing_fixed']:.2f}"
                    if (t["processing_pct"] > 0 or t["processing_fixed"] > 0)
                    else "Included in MoR fee"
                )
                t_rows_list.append(
                    f"<tr><td><strong>{esc(t['name'])}</strong></td><td>{fmt_usd(t['monthly_fee'])}/mo</td>"
                    f"<td>{t['platform_pct']:.1f}%{pf_extra}</td>"
                    f"<td>{proc_txt}</td></tr>"
                )
            tier_rows = "".join(t_rows_list)

        # Milestone breakdown table + links to scenario pages
        ms_table_rows = []
        scenario_cards = []
        for m in cat["milestones"]:
            mr = calculate_platform_cost(p, cat, m["a"], m["b"])
            sc_slug = f"{p['id']}-fees-at-{m['slug_part']}"
            if cat["mode"] == "automation":
                col_detail = f"{mr['units_needed']:,} {mr['unit_label']}/mo"
                col_net = "N/A (Ops Tool)"
            else:
                col_detail = f"{fmt_usd(mr['gross_revenue'])}/mo ({mr['transactions']:,} tx)"
                col_net = f"{fmt_usd(mr['net_monthly'])}/mo ({100.0 - mr['effective_rate_pct']:.1f}% kept)"
            ms_table_rows.append(
                f"<tr><td><a href='/scenarios/{esc(sc_slug)}/'><strong>{esc(m['label'])}</strong></a></td>"
                f"<td>{esc(col_detail)}</td><td>{esc(mr['tier_name'])}</td>"
                f"<td><strong>{fmt_usd(mr['total_monthly_cost'])}/mo</strong> ({fmt_usd(mr['total_annual_cost'])}/yr)</td>"
                f"<td>{esc(col_net)}</td></tr>"
            )
            scenario_cards.append(f"""
            <a class="card" href="/scenarios/{esc(sc_slug)}/">
              <h3>{esc(p["name"])} at {esc(m["label"])}</h3>
              <p>Total cost: <strong>{fmt_usd(mr["total_monthly_cost"])}/mo</strong> ({fmt_usd(mr["total_annual_cost"])}/yr) on {esc(mr["tier_name"])}.</p>
              <span style="font-size:0.83rem;color:#34d399;font-weight:700;">View full payout math &rarr;</span>
            </a>
            """)

        # Matchups involving this platform
        related_vs = []
        for pa, pb in pairs_by_cat[cat["id"]]:
            if pa["id"] == p["id"] or pb["id"] == p["id"]:
                other = pb if pa["id"] == p["id"] else pa
                ro = calculate_platform_cost(other, cat, cat["input_a"]["default"], cat["input_b"]["default"])
                diff_yr = def_res["total_annual_cost"] - ro["total_annual_cost"]
                note = (
                    f"{other['name']} saves you {fmt_usd(diff_yr)}/yr"
                    if diff_yr > 1
                    else (f"{p['name']} saves you {fmt_usd(abs(diff_yr))}/yr" if diff_yr < -1 else "Nearly identical annual fees")
                )
                related_vs.append(f"""
                <a class="card" href="/compare/{esc(pa['id'])}-vs-{esc(pb['id'])}-calculator/">
                  <h3>{esc(p["name"])} vs {esc(other["name"])}</h3>
                  <p>{esc(note)} at benchmark volume.</p>
                  <span style="font-size:0.83rem;color:#38bdf8;font-weight:600;">Compare side-by-side &rarr;</span>
                </a>
                """)

        pros_li = "".join(f"<li>{esc(item)}</li>" for item in p["pros"])
        cons_li = "".join(f"<li>{esc(item)}</li>" for item in p["cons"])

        if cheapest["platform_id"] == p["id"]:
            alt_answer = f"At benchmark volume, {p['name']} is already the lowest-cost option in our {cat['name']} category at {fmt_usd(def_res['total_annual_cost'])}/year."
        else:
            save_amt = def_res["total_annual_cost"] - cheapest["total_annual_cost"]
            alt_answer = f"Switching from {p['name']} ({fmt_usd(def_res['total_annual_cost'])}/yr) to {cheapest['platform_name']} ({fmt_usd(cheapest['total_annual_cost'])}/yr) saves {fmt_usd(save_amt)}/year at benchmark volume."

        plat_faqs = [
            (
                f"How much does {p['name']} take in fees in {year}?",
                f"{p['summary']} At our benchmark scenario, {p['name']}'s optimal tier ({def_res['tier_name']}) costs {fmt_usd(def_res['total_monthly_cost'])}/month or {fmt_usd(def_res['total_annual_cost'])}/year including processing.",
            ),
            (
                f"What is the cheapest alternative to {p['name']}?",
                alt_answer,
            ),
            (
                f"Who is {p['name']} best suited for?",
                f"{p['name']} is best for: {p['best_for']}.",
            ),
        ]
        plat_faq_html, plat_faq_schema = render_faq_section(plat_faqs)
        app_schema = {
            "@context": "https://schema.org",
            "@type": "SoftwareApplication",
            "name": f"{p['name']} Fee & Take-Home Calculator",
            "applicationCategory": "BusinessApplication",
            "operatingSystem": "Web",
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
            "description": p["summary"],
        }

        plat_body = f"""
        <section class="hero">
          <div class="breadcrumbs">
            <a href="/">Home</a> <span>/</span>
            <a href="/category/{esc(cat['id'])}/">{esc(cat["name"])}</a> <span>/</span>
            <span>{esc(p["name"])} Fee Calculator</span>
          </div>
          <span class="badge-pill">{esc(year)} Verified Fee Formula &bull; Live Alternatives Comparison</span>
          <h1>{esc(p["name"])} Fee &amp; Pricing Calculator ({year}): Exact Net Take-Home Pay</h1>
          <p class="subtitle">{esc(p["summary"])} Drag the sliders below to see your exact {esc(p["name"])} fees and how much you could save with {esc(cat["short_name"].lower())} alternatives.</p>
          <div style="margin-top:1rem;display:flex;gap:0.75rem;flex-wrap:wrap;">
            <a class="btn-secondary" href="{esc(aff_p['url'])}" target="_blank" rel="nofollow sponsored noopener">Visit Official {esc(p["name"])} Pricing &nearr;</a>
            <a class="btn-secondary" href="/category/{esc(cat['id'])}/">See All {esc(cat["short_name"])} Tools</a>
          </div>
        </section>

        {render_calc_widget(categories, cat, focus_platform_id=p["id"])}

        <section class="section">
          <h2>{esc(p["name"])} Published Pricing &amp; Transaction Fee Tiers</h2>
          <div class="table-wrap">
            <table>
              <thead>{tier_head}</thead>
              <tbody>{tier_rows}</tbody>
            </table>
          </div>
        </section>

        <section class="section">
          <h2>{esc(p["name"])} Fee Breakdown by Volume Milestone</h2>
          <div class="table-wrap">
            <table>
              <thead>
                <tr><th>Milestone</th><th>Gross / Usage</th><th>Optimal Tier</th><th>Total Fees</th><th>Net Take-Home</th></tr>
              </thead>
              <tbody>{"".join(ms_table_rows)}</tbody>
            </table>
          </div>
        </section>

        <section class="section">
          <h2>{esc(p["name"])} Pros, Cons &amp; Best Use Case</h2>
          <p class="section-lead"><strong>Best for:</strong> {esc(p["best_for"])}.</p>
          <div class="pros-cons">
            <div class="list-card">
              <h3 style="color:#34d399;">&#10003; Strengths of {esc(p["name"])}</h3>
              <ul>{pros_li}</ul>
            </div>
            <div class="list-card">
              <h3 style="color:#fb7185;">&#10005; Watch-Outs &amp; Fee Traps</h3>
              <ul>{cons_li}</ul>
            </div>
          </div>
        </section>

        <section class="section">
          <h2>Compare {esc(p["name"])} Against Alternatives</h2>
          <div class="card-grid">{"".join(related_vs)}</div>
        </section>

        <section class="section">
          <h2>Deep-Dive {esc(p["name"])} Milestone Scenarios</h2>
          <div class="card-grid">{"".join(scenario_cards)}</div>
        </section>

        {render_product_banner(monetization)}
        {plat_faq_html}
        """

        url_path = f"/calculators/{p['id']}-fee-calculator/"
        register_page(
            f"calculators/{p['id']}-fee-calculator/index.html",
            url_path,
            render_layout(
                title=f"{p['name']} Fee Calculator ({year}) — Take-Home Pay & Cheaper Alternatives",
                description=f"Calculate exact {p['name']} transaction fees, Stripe processing costs, and net payout in {year}. Compare {p['name']} vs {cheapest['platform_name']} and more.",
                canonical_path=url_path,
                body_html=plat_body,
                categories=categories,
                monetization=monetization,
                schemas=[app_schema, plat_faq_schema],
            ),
        )

    # 5. Build Head-to-Head A vs B Comparison Pages (/compare/<a-vs-b-calculator>/)
    for cat, pa, pb in all_pairs:
        ra = calculate_platform_cost(pa, cat, cat["input_a"]["default"], cat["input_b"]["default"])
        rb = calculate_platform_cost(pb, cat, cat["input_a"]["default"], cat["input_b"]["default"])
        winner = pa if ra["total_annual_cost"] <= rb["total_annual_cost"] else pb
        loser = pb if winner["id"] == pa["id"] else pa
        annual_diff = abs(ra["total_annual_cost"] - rb["total_annual_cost"])
        breakeven_text = find_breakeven_summary(pa, pb, cat)

        ms_vs_rows = []
        for m in cat["milestones"]:
            mra = calculate_platform_cost(pa, cat, m["a"], m["b"])
            mrb = calculate_platform_cost(pb, cat, m["a"], m["b"])
            m_diff = abs(mra["total_annual_cost"] - mrb["total_annual_cost"])
            if m_diff < 1:
                win_badge = "Tie"
            elif mra["total_annual_cost"] < mrb["total_annual_cost"]:
                win_badge = f"{pa['name']} saves {fmt_usd(m_diff)}/yr"
            else:
                win_badge = f"{pb['name']} saves {fmt_usd(m_diff)}/yr"
            ms_vs_rows.append(
                f"<tr><td><strong>{esc(m['label'])}</strong></td>"
                f"<td>{fmt_usd(mra['total_monthly_cost'])}/mo <span style='color:var(--text-muted);font-size:0.8rem;'>({esc(mra['tier_name'])})</span></td>"
                f"<td>{fmt_usd(mrb['total_monthly_cost'])}/mo <span style='color:var(--text-muted);font-size:0.8rem;'>({esc(mrb['tier_name'])})</span></td>"
                f"<td><strong style='color:#34d399;'>{esc(win_badge)}</strong></td></tr>"
            )

        sibling_vs = []
        for oa, ob in pairs_by_cat[cat["id"]]:
            if (oa["id"], ob["id"]) != (pa["id"], pb["id"]) and (
                oa["id"] in (pa["id"], pb["id"]) or ob["id"] in (pa["id"], pb["id"])
            ):
                sibling_vs.append(f"""
                <a class="card" href="/compare/{esc(oa['id'])}-vs-{esc(ob['id'])}-calculator/">
                  <h3>{esc(oa["name"])} vs {esc(ob["name"])}</h3>
                  <p>Compare {esc(oa["name"])} and {esc(ob["name"])} fees side-by-side.</p>
                  <span style="font-size:0.83rem;color:#38bdf8;font-weight:600;">Open calculator &rarr;</span>
                </a>
                """)

        vs_faqs = [
            (
                f"Is {pa['name']} or {pb['name']} cheaper in {year}?",
                f"At benchmark {cat['short_name'].lower()} volume, {winner['name']} is cheaper—costing {fmt_usd(min(ra['total_annual_cost'], rb['total_annual_cost']))}/year vs {loser['name']}'s {fmt_usd(max(ra['total_annual_cost'], rb['total_annual_cost']))}/year (a savings of {fmt_usd(annual_diff)}/year).",
            ),
            (
                f"Where is the break-even point between {pa['name']} and {pb['name']}?",
                breakeven_text,
            ),
            (
                f"When should I choose {pa['name']} over {pb['name']}?",
                f"Choose {pa['name']} if you match: {pa['best_for']}. Choose {pb['name']} if you match: {pb['best_for']}.",
            ),
        ]
        vs_faq_html, vs_faq_schema = render_faq_section(vs_faqs)

        vs_body = f"""
        <section class="hero">
          <div class="breadcrumbs">
            <a href="/">Home</a> <span>/</span>
            <a href="/category/{esc(cat['id'])}/">{esc(cat["name"])}</a> <span>/</span>
            <span>{esc(pa["name"])} vs {esc(pb["name"])}</span>
          </div>
          <span class="badge-pill">Head-to-Head Fee &amp; Break-Even Calculator ({year})</span>
          <h1>{esc(pa["name"])} vs {esc(pb["name"])} Fee Calculator ({year}): Which Keeps More Profit?</h1>
          <p class="subtitle">Compare {esc(pa["name"])} and {esc(pb["name"])} monthly plans, transaction percentages, and Stripe processing costs side-by-side.</p>
        </section>

        {render_calc_widget(categories, cat, platforms_filter=[pa["id"], pb["id"]])}

        <section class="section">
          <h2>Break-Even Analysis: {esc(pa["name"])} vs {esc(pb["name"])}</h2>
          <div class="card" style="border-color:rgba(16,185,129,0.4);">
            <h3>Key Crossover Rule</h3>
            <p style="font-size:0.98rem;color:var(--text);margin-bottom:0;">{esc(breakeven_text)}</p>
          </div>
        </section>

        <section class="section">
          <h2>Side-by-Side Cost Table Across 4 Milestones</h2>
          <div class="table-wrap">
            <table>
              <thead>
                <tr><th>Volume Milestone</th><th>{esc(pa["name"])} Total Cost</th><th>{esc(pb["name"])} Total Cost</th><th>Winner &amp; 1-Yr Savings</th></tr>
              </thead>
              <tbody>{"".join(ms_vs_rows)}</tbody>
            </table>
          </div>
        </section>

        <section class="section">
          <h2>Feature &amp; Tradeoff Comparison</h2>
          <div class="pros-cons">
            <div class="list-card">
              <h3>{esc(pa["name"])} Overview</h3>
              <p style="color:var(--text-muted);font-size:0.88rem;margin-bottom:0.7rem;"><strong>Best for:</strong> {esc(pa["best_for"])}</p>
              <ul>{"".join(f"<li>{esc(x)}</li>" for x in pa["pros"])}</ul>
              <div style="margin-top:0.9rem;"><a href="/calculators/{esc(pa['id'])}-fee-calculator/">Full {esc(pa["name"])} Fee Calculator &rarr;</a></div>
            </div>
            <div class="list-card">
              <h3>{esc(pb["name"])} Overview</h3>
              <p style="color:var(--text-muted);font-size:0.88rem;margin-bottom:0.7rem;"><strong>Best for:</strong> {esc(pb["best_for"])}</p>
              <ul>{"".join(f"<li>{esc(x)}</li>" for x in pb["pros"])}</ul>
              <div style="margin-top:0.9rem;"><a href="/calculators/{esc(pb['id'])}-fee-calculator/">Full {esc(pb["name"])} Fee Calculator &rarr;</a></div>
            </div>
          </div>
        </section>

        <section class="section">
          <h2>Related {esc(cat["short_name"])} Comparisons</h2>
          <div class="card-grid">{"".join(sibling_vs[:6])}</div>
        </section>

        {render_product_banner(monetization)}
        {vs_faq_html}
        """

        slug = f"{pa['id']}-vs-{pb['id']}-calculator"
        url_path = f"/compare/{slug}/"
        register_page(
            f"compare/{slug}/index.html",
            url_path,
            render_layout(
                title=f"{pa['name']} vs {pb['name']} Calculator ({year}) — Save {fmt_usd(annual_diff)}/yr",
                description=f"Interactive {pa['name']} vs {pb['name']} fee & pricing calculator for {year}. See exact transaction fees, break-even volume, and 1-year net payout difference.",
                canonical_path=url_path,
                body_html=vs_body,
                categories=categories,
                monetization=monetization,
                schemas=[vs_faq_schema],
            ),
        )

    # 6. Build Long-Tail Milestone Scenario Pages (/scenarios/<plat>-fees-at-<milestone>/)
    for p in platforms:
        cat = cat_map[p["category"]]
        c_plats = plat_by_cat[cat["id"]]
        for m in cat["milestones"]:
            sc_slug = f"{p['id']}-fees-at-{m['slug_part']}"
            res = calculate_platform_cost(p, cat, m["a"], m["b"])
            ranked_m = rank_category_platforms(c_plats, cat, m["a"], m["b"])
            winner_m = ranked_m[0]
            aff_win = monetization["affiliate_links"].get(winner_m["platform_id"], {"url": "#"})
            save_yr = max(0.0, res["total_annual_cost"] - winner_m["total_annual_cost"])
            save_3yr = save_yr * 3.0

            comp_rows = []
            for r in ranked_m:
                aff_r = monetization["affiliate_links"].get(r["platform_id"], {"url": "#"})
                delta = r["total_annual_cost"] - winner_m["total_annual_cost"]
                delta_txt = "Lowest Cost (#1)" if delta < 1 else f"+{fmt_usd(delta)}/yr more"
                net_col = f"{fmt_usd(r['net_monthly'])}/mo" if cat["mode"] != "automation" else f"{r['units_needed']:,} {r['unit_label']}"
                comp_rows.append(
                    f"<tr><td><strong>#{r['rank']} {esc(r['platform_name'])}</strong> ({esc(r['tier_name'])})</td>"
                    f"<td><strong>{fmt_usd(r['total_monthly_cost'])}/mo</strong></td>"
                    f"<td>{fmt_usd(r['total_annual_cost'])}/yr</td>"
                    f"<td>{esc(net_col)}</td>"
                    f"<td>{esc(delta_txt)}</td>"
                    f"<td><a href='{esc(aff_r['url'])}' target='_blank' rel='nofollow sponsored noopener'>Try &nearr;</a></td></tr>"
                )

            other_ms_links = []
            for om in cat["milestones"]:
                if om["slug_part"] != m["slug_part"]:
                    om_r = calculate_platform_cost(p, cat, om["a"], om["b"])
                    other_ms_links.append(f"""
                    <a class="card" href="/scenarios/{esc(p['id'])}-fees-at-{esc(om['slug_part'])}/">
                      <h3>{esc(p["name"])} at {esc(om["label"])}</h3>
                      <p>Estimated cost: <strong>{fmt_usd(om_r["total_monthly_cost"])}/mo</strong> ({fmt_usd(om_r["total_annual_cost"])}/yr).</p>
                      <span style="font-size:0.83rem;color:#38bdf8;font-weight:600;">See breakdown &rarr;</span>
                    </a>
                    """)

            if cat["mode"] == "automation":
                headline_q = f"How much does {p['name']} cost at {m['label']}?"
                headline_a = (
                    f"Running {m['label']} on {p['name']} requires {res['units_needed']:,} {res['unit_label']}/month. "
                    f"The optimal {p['name']} plan ({res['tier_name']}) costs {fmt_usd(res['total_monthly_cost'])}/month "
                    f"({fmt_usd(res['total_annual_cost'])}/year, or {fmt_usd(res['three_year_cost'])} over 3 years)."
                )
            else:
                headline_q = f"How much does {p['name']} take at {m['label']}?"
                headline_a = (
                    f"At {m['label']} ({fmt_usd(res['gross_revenue'])}/mo gross across {res['transactions']:,} transactions), "
                    f"{p['name']} deducts {fmt_usd(res['total_monthly_cost'])}/month ({res['effective_rate_pct']:.1f}% effective take rate) "
                    f"including processing—leaving {fmt_usd(res['net_monthly'])}/month in net payout ({fmt_usd(res['total_annual_cost'])}/year in total fees)."
                )

            sc_faqs = [
                (headline_q, headline_a),
                (
                    f"How much can I save at {m['label']} by switching away from {p['name']}?",
                    (
                        f"{p['name']} is already the #1 lowest-cost option in this category at {m['label']}!"
                        if save_yr < 1
                        else f"At {m['label']}, switching from {p['name']} to {winner_m['platform_name']} ({winner_m['tier_name']}) cuts your annual fees from {fmt_usd(res['total_annual_cost'])}/yr to {fmt_usd(winner_m['total_annual_cost'])}/yr—saving {fmt_usd(save_yr)}/year ({fmt_usd(save_3yr)} over 3 years)."
                    ),
                ),
            ]
            sc_faq_html, sc_faq_schema = render_faq_section(sc_faqs)

            savings_box = ""
            if save_yr >= 1:
                savings_box = f"""
                <div class="winner-callout">
                  <div class="winner-text">
                    <h3>Save {fmt_usd(save_yr)}/year ({fmt_usd(save_3yr)} over 3 years) at {esc(m["label"])}</h3>
                    <p>{esc(p["name"])} costs <strong>{fmt_usd(res["total_annual_cost"])}/yr</strong> at this milestone vs <strong>{fmt_usd(winner_m["total_annual_cost"])}/yr</strong> on {esc(winner_m["platform_name"])} ({esc(winner_m["tier_name"])}).</p>
                  </div>
                  <a class="btn-primary" href="{esc(aff_win['url'])}" target="_blank" rel="nofollow sponsored noopener">Switch to {esc(winner_m["platform_name"])} &rarr;</a>
                </div>
                """

            sc_body = f"""
            <section class="hero">
              <div class="breadcrumbs">
                <a href="/">Home</a> <span>/</span>
                <a href="/calculators/{esc(p['id'])}-fee-calculator/">{esc(p["name"])} Calculator</a> <span>/</span>
                <span>{esc(m["label"])}</span>
              </div>
              <span class="badge-pill">Pre-Loaded Scenario Analysis &bull; {year} Pricing</span>
              <h1>{esc(p["name"])} Fees at {esc(m["label"])} ({year} Breakdown)</h1>
              <p class="subtitle">{esc(headline_a)}</p>
            </section>

            {savings_box}

            {render_calc_widget(categories, cat, focus_platform_id=p["id"], init_a=m["a"], init_b=m["b"])}

            <section class="section">
              <h2>All {esc(cat["name"])} Ranked at {esc(m["label"])}</h2>
              <div class="table-wrap">
                <table>
                  <thead>
                    <tr><th>Rank &amp; Platform</th><th>Monthly Cost</th><th>Annual Cost</th><th>Net / Volume</th><th>Difference</th><th>Link</th></tr>
                  </thead>
                  <tbody>{"".join(comp_rows)}</tbody>
                </table>
              </div>
            </section>

            <section class="section">
              <h2>Other {esc(p["name"])} Volume Milestones</h2>
              <div class="card-grid">{"".join(other_ms_links)}</div>
            </section>

            {render_product_banner(monetization)}
            {sc_faq_html}
            """

            url_path = f"/scenarios/{sc_slug}/"
            register_page(
                f"scenarios/{sc_slug}/index.html",
                url_path,
                render_layout(
                    title=f"{p['name']} Fees at {m['label']} ({year}) — {fmt_usd(res['total_monthly_cost'])}/mo Cost Breakdown",
                    description=headline_a,
                    canonical_path=url_path,
                    body_html=sc_body,
                    categories=categories,
                    monetization=monetization,
                    schemas=[sc_faq_schema],
                ),
            )

    # 7. Dedicated Digital Product Sales Page (/digital-product/)
    dp = monetization["digital_product"]
    gumroad_link = dp.get("gumroad_url_override", "").strip()
    buy_href = gumroad_link if gumroad_link else "/downloads/free-fee-audit-sample-2027.csv"
    buy_label = (
        f"Buy Now — Instant Access ({dp['price_display']}) →"
        if gumroad_link
        else "Download Free Starter Audit CSV (Full $19 Gumroad Pack Ready)"
    )

    dp_body = f"""
    <section class="hero">
      <span class="badge-pill">Digital Financial Toolkit &bull; Google Sheets + Excel + Notion Playbook</span>
      <h1>{esc(dp["title"])}</h1>
      <p class="subtitle">{esc(dp["subtitle"])}</p>
      <div id="get-instant-access" style="margin-top:1.35rem;display:flex;gap:0.9rem;align-items:center;flex-wrap:wrap;">
        <a class="btn-primary" href="{esc(buy_href)}"{" target='_blank' rel='noopener'" if gumroad_link else ""}>{esc(buy_label)}</a>
        <a class="btn-secondary" href="/downloads/free-fee-audit-sample-2027.csv">Download Free 29-Platform Sample CSV</a>
      </div>
    </section>

    <section class="section">
      <h2>What's Inside the {year} Margin OS Pack</h2>
      <div class="card-grid">
        <div class="card">
          <h3>1. 29-Platform Break-Even Matrix (CSV / Sheets)</h3>
          <p>Pre-built formulas comparing Substack, Beehiiv, Gumroad, Lemon Squeezy, Payhip, Skool, Kajabi, Shopify, Make, n8n, and more across custom AOV and refund rates.</p>
        </div>
        <div class="card">
          <h3>2. Creator &amp; Micro-SaaS Unit Economics Simulator</h3>
          <p>Model CAC, churn, LTV, Stripe international FX surcharges (+1.5%), affiliate payouts, and net founder take-home pay over 12 to 36 months.</p>
        </div>
        <div class="card">
          <h3>3. Tax Set-Aside &amp; Monthly Payout Tracker</h3>
          <p>Clean monthly ledger separating gross sales, Merchant-of-Record VAT deductions, processor fees, SaaS overhead, and quarterly tax reserves.</p>
        </div>
        <div class="card">
          <h3>4. The Zero-Leak Migration Playbook</h3>
          <p>Step-by-step checklists for migrating paid subscribers from Substack to Beehiiv, Gumroad to Lemon Squeezy/Payhip, or Zapier to Make/n8n without losing recurring billing.</p>
        </div>
      </div>
    </section>

    <section class="section">
      <h2>Why Over 90% of Solo Creators Overpay by $1,500+/Year</h2>
      <div class="card">
        <p style="font-size:0.97rem;color:var(--text);margin-bottom:0.65rem;">
          A single migration from a 10%-cut platform to a flat-fee stack at $2,500/month in sales recovers <strong>$2,400+ every single year</strong>—paying back a {esc(dp["price_display"])} spreadsheet model more than <strong>125x over</strong> in year one.
        </p>
        <p style="margin-bottom:0;">Includes lifetime {year} pricing updates and works immediately in Google Sheets, Excel, LibreOffice Calc, and Numbers.</p>
      </div>
    </section>
    """
    register_page(
        "digital-product/index.html",
        "/digital-product/",
        render_layout(
            title=f"{dp['title']} ({dp['price_display']}) — MarginStack Financial Model",
            description=dp["subtitle"],
            canonical_path="/digital-product/",
            body_html=dp_body,
            categories=categories,
            monetization=monetization,
        ),
    )

    # 8. Trust, Methodology & Legal Compliance Pages (Essential for Affiliate & AdSense Approval)
    legal_pages = [
        (
            "about",
            f"About & Pricing Methodology — {monetization['brand']['name']}",
            "How MarginStack verifies SaaS pricing tiers, Merchant of Record fees, and payment processing formulas.",
            f"""
            <section class="hero">
              <h1>Methodology &amp; How We Calculate Platform Fees</h1>
              <p class="subtitle">Why we built {esc(monetization['brand']['name'])} and how every calculator number is verified.</p>
            </section>
            <section class="section">
              <div class="card">
                <h3>1. Total Cost = Subscription + Platform Cut + Payment Processing</h3>
                <p>Many platform pricing pages advertise "0% transaction fees" while omitting the mandatory 2.9% + $0.30 Stripe/PayPal processing fee—or advertise "$0/month" while burying stacked percentage + per-sale fixed fees. Every MarginStack calculator combines all three layers so comparisons are apples-to-apples.</p>
                <h3>2. Automatic Optimal Tier Selection</h3>
                <p>When a platform offers multiple tiers (for example, Payhip's Free 5% vs Plus $29 + 2% vs Pro $99 + 0%, or Skool's $9 Hobby vs $99 Pro), our engine automatically selects whichever tier gives you the lowest total monthly cost at your chosen slider value.</p>
                <h3>3. Editorial Independence</h3>
                <p>Rankings are sorted strictly mathematically from lowest total fee to highest total fee—never altered by partner relationships.</p>
              </div>
            </section>
            """,
        ),
        (
            "affiliate-disclosure",
            f"Affiliate Disclosure — {monetization['brand']['name']}",
            "FTC-compliant affiliate & partner relationship disclosure for MarginStack.",
            f"""
            <section class="hero">
              <h1>Affiliate &amp; Partner Disclosure</h1>
              <p class="subtitle">Transparency notice in compliance with FTC guidelines.</p>
            </section>
            <section class="section">
              <div class="card">
                <p>{esc(monetization['brand']['name'])} provides 100% free interactive calculators without paywalls or mandatory email gates. To fund ongoing maintenance and pricing verification, some outbound links to software platforms on this website are affiliate/referral links.</p>
                <p>If you click a partner link and choose to sign up for a paid plan, we may earn a referral commission at <strong>zero additional cost to you</strong> (and in some cases, partner links unlock extended free trials or discounts).</p>
                <p style="margin-bottom:0;">Partner status never changes our calculator math: every leaderboard on this site sorts platforms strictly by lowest calculated cost for the inputs you select.</p>
              </div>
            </section>
            """,
        ),
        (
            "privacy",
            f"Privacy Policy — {monetization['brand']['name']}",
            "Privacy policy for MarginStack calculator users.",
            f"""
            <section class="hero">
              <h1>Privacy Policy</h1>
              <p class="subtitle">Effective Year: {year}</p>
            </section>
            <section class="section">
              <div class="card">
                <h3>1. Client-Side Calculations</h3>
                <p>All revenue, subscriber, and workflow numbers you enter into MarginStack sliders are computed locally inside your browser via JavaScript and are never stored in a personal database.</p>
                <h3>2. Analytics &amp; Cookies</h3>
                <p>We may use privacy-friendly aggregate traffic analytics and standard affiliate attribution cookies when you click outbound partner links so partner networks can credit referrals properly.</p>
                <h3>3. Contact</h3>
                <p style="margin-bottom:0;">For privacy inquiries, contact: {esc(monetization['brand']['support_email'])}.</p>
              </div>
            </section>
            """,
        ),
        (
            "terms",
            f"Terms of Use — {monetization['brand']['name']}",
            "Terms of use and financial estimate disclaimer for MarginStack.",
            f"""
            <section class="hero">
              <h1>Terms of Use &amp; Disclaimer</h1>
              <p class="subtitle">Informational estimates notice.</p>
            </section>
            <section class="section">
              <div class="card">
                <p>All calculators, break-even tables, and comparison guides on {esc(monetization['brand']['name'])} are provided for informational and educational estimation purposes only and do not constitute formal accounting, tax, or legal advice.</p>
                <p style="margin-bottom:0;">Software vendors periodically adjust subscription tiers, international card FX fees, and promotional rates. Always verify current pricing on the vendor's official pricing page before committing to an annual contract.</p>
              </div>
            </section>
            """,
        ),
    ]
    for slug, title, desc, body in legal_pages:
        register_page(
            f"{slug}/index.html",
            f"/{slug}/",
            render_layout(
                title=title,
                description=desc,
                canonical_path=f"/{slug}/",
                body_html=body,
                categories=categories,
                monetization=monetization,
            ),
        )

    # 9. Technical SEO: sitemap.xml, robots.txt, llms.txt, llms-full.txt
    url_entries = "".join(
        f"  <url><loc>{esc(domain + path)}</loc><lastmod>{today_iso}</lastmod></url>\n"
        for path in sitemap_paths
    )
    write_text(
        "sitemap.xml",
        f'<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{url_entries}</urlset>\n',
    )
    write_text(
        "robots.txt",
        f"User-agent: *\nAllow: /\n\nSitemap: {domain}/sitemap.xml\n",
    )

    # AI Search Engine Discovery (ChatGPT Search, Perplexity, Claude)
    llms_lines = [
        f"# {monetization['brand']['name']} ({year})",
        f"> {monetization['brand']['tagline']}",
        "",
        "Interactive fee, payout, and tier break-even calculators across 29 creator, digital product, course, e-commerce, freelance, and automation platforms.",
        "",
        "## Category Hubs",
    ]
    for c in categories:
        llms_lines.append(f"- [{c['name']}]({domain}/category/{c['id']}/): {c['description']}")
    llms_lines.append("\n## Top Platform Fee Calculators")
    for p in platforms:
        llms_lines.append(f"- [{p['name']} Fee Calculator]({domain}/calculators/{p['id']}-fee-calculator/): {p['summary']}")
    write_text("llms.txt", "\n".join(llms_lines) + "\n")

    llms_full = list(llms_lines)
    llms_full.append("\n## Benchmark Annual Cost Reference")
    for c in categories:
        llms_full.append(f"\n### {c['name']} (Default: {c['input_a']['default']} {c['input_a']['unit']}, {c['input_b']['default']} {c['input_b']['unit']})")
        for r in rank_category_platforms(plat_by_cat[c["id"]], c, c["input_a"]["default"], c["input_b"]["default"]):
            llms_full.append(
                f"- #{r['rank']} {r['platform_name']} ({r['tier_name']}): ${r['total_monthly_cost']:.2f}/mo (${r['total_annual_cost']:.2f}/yr)"
            )
    write_text("llms-full.txt", "\n".join(llms_full) + "\n")

    print(f"Built {len(sitemap_paths)} HTML pages + sitemap.xml + llms.txt into {DIST}")


if __name__ == "__main__":
    main()
