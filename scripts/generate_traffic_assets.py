#!/usr/bin/env python3
"""Faceless Social Traffic & Infographic Asset Generator for MarginStack.

Automatically generates:
1. 12 Portrait 1080x1350 SVG Infographic Comparison Cards (for Pinterest, X, Reddit, LinkedIn)
2. Ready-to-post Reddit transparent math threads (marketing_assets/reddit_value_posts.md)
3. 30 Days of X / Threads / LinkedIn data hooks (marketing_assets/30_day_social_calendar.md)
4. 12 Faceless TikTok / YouTube Shorts / Reels screen-recording scripts (marketing_assets/faceless_shorts_scripts.md)
"""

from __future__ import annotations
import html
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.pricing_math import calculate_platform_cost  # noqa: E402

OUT_DIR = ROOT / "marketing_assets"
CARDS_DIR = OUT_DIR / "infographic_cards_svg"


TOP_MATCHUPS = [
    ("newsletters", "substack", "beehiiv", "r/Newsletters or r/Substack", 500, 10),
    ("newsletters", "substack", "ghost", "r/Blogging or r/Newsletters", 800, 10),
    ("digital-products", "gumroad", "lemon-squeezy", "r/SideProject or r/indiehackers", 5000, 25),
    ("digital-products", "gumroad", "payhip", "r/passive_income or r/DigitalMarketing", 5000, 20),
    ("digital-products", "gumroad", "stan-store", "r/Creators or r/Tiktokhelp", 4000, 29),
    ("courses-communities", "patreon", "skool", "r/Patreon or r/CourseCreation", 5000, 49),
    ("courses-communities", "teachable", "thinkific", "r/OnlineCourses or r/Entrepreneur", 4000, 99),
    ("automation-ai", "zapier", "make", "r/automation or r/SaaS", 10000, 6),
    ("automation-ai", "zapier", "n8n-cloud", "r/n8n or r/AI_Agents", 15000, 8),
    ("ecommerce-web", "shopify", "woocommerce-hostinger", "r/ecommerce or r/smallbusiness", 10000, 50),
    ("ecommerce-web", "webflow", "framer", "r/web_design or r/webflow", 8000, 60),
    ("freelance", "fiverr", "contra", "r/freelance or r/Upwork", 6000, 1000),
]


def esc(val: object) -> str:
    return html.escape(str(val), quote=True)


def make_infographic_svg(
    *,
    badge: str,
    headline: str,
    scenario_line: str,
    loser_name: str,
    loser_annual: float,
    loser_tier: str,
    winner_name: str,
    winner_annual: float,
    winner_tier: str,
    domain_label: str,
    calc_path: str,
) -> str:
    savings = max(0.0, loser_annual - winner_annual)
    three_yr = savings * 3.0
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1350" viewBox="0 0 1080 1350">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#0b1120"/>
      <stop offset="100%" stop-color="#172554"/>
    </linearGradient>
  </defs>
  <rect width="1080" height="1350" fill="url(#bg)"/>
  <rect x="54" y="54" width="972" height="1242" rx="34" fill="#111827" stroke="#263248" stroke-width="3"/>

  <!-- Pill -->
  <rect x="104" y="114" width="460" height="50" rx="25" fill="#064e3b" stroke="#10b981" stroke-width="2"/>
  <text x="134" y="147" fill="#34d399" font-family="Inter, Arial, sans-serif" font-size="21" font-weight="800" letter-spacing="1">{esc(badge.upper())}</text>

  <!-- Title -->
  <text x="104" y="246" fill="#f8fafc" font-family="Inter, Arial, sans-serif" font-size="54" font-weight="900">{esc(headline)}</text>
  <text x="104" y="306" fill="#94a3b8" font-family="Inter, Arial, sans-serif" font-size="27" font-weight="600">{esc(scenario_line)}</text>

  <!-- Expensive Card -->
  <rect x="104" y="366" width="872" height="230" rx="24" fill="#26121e" stroke="#f43f5e" stroke-width="2.5"/>
  <text x="148" y="428" fill="#fda4af" font-family="Inter, Arial, sans-serif" font-size="26" font-weight="800">{esc(loser_name.upper())} ({esc(loser_tier)})</text>
  <text x="148" y="514" fill="#ffffff" font-family="Inter, Arial, sans-serif" font-size="64" font-weight="900">${loser_annual:,.0f} / year in fees</text>
  <text x="148" y="564" fill="#fecdd3" font-family="Inter, Arial, sans-serif" font-size="23" font-weight="600">(${loser_annual/12.0:,.0f}/month total platform + payment fees)</text>

  <!-- Cheaper Winner Card -->
  <rect x="104" y="636" width="872" height="230" rx="24" fill="#062e26" stroke="#10b981" stroke-width="3"/>
  <text x="148" y="698" fill="#6ee7b7" font-family="Inter, Arial, sans-serif" font-size="26" font-weight="800">WINNER: {esc(winner_name.upper())} ({esc(winner_tier)})</text>
  <text x="148" y="784" fill="#ffffff" font-family="Inter, Arial, sans-serif" font-size="64" font-weight="900">${winner_annual:,.0f} / year in fees</text>
  <text x="148" y="834" fill="#a7f3d0" font-family="Inter, Arial, sans-serif" font-size="23" font-weight="600">(${winner_annual/12.0:,.0f}/month total platform + payment fees)</text>

  <!-- Savings Callout -->
  <rect x="104" y="914" width="872" height="220" rx="24" fill="#10b981"/>
  <text x="148" y="978" fill="#022c22" font-family="Inter, Arial, sans-serif" font-size="25" font-weight="900" letter-spacing="1">PROFIT KEPT IN YOUR POCKET</text>
  <text x="148" y="1058" fill="#022c22" font-family="Inter, Arial, sans-serif" font-size="68" font-weight="900">+${savings:,.0f} / YEAR SAVED</text>
  <text x="148" y="1108" fill="#064e3b" font-family="Inter, Arial, sans-serif" font-size="25" font-weight="800">That is +${three_yr:,.0f} saved over 3 years at the exact same volume.</text>

  <!-- Footer URL -->
  <text x="104" y="1212" fill="#94a3b8" font-family="DejaVu Sans, Inter, Arial, sans-serif" font-size="22" font-weight="700">Run your exact numbers free (interactive slider):</text>
  <text x="104" y="1252" fill="#34d399" font-family="DejaVu Sans, Inter, Arial, sans-serif" font-size="18" font-weight="800">{esc(domain_label)}{esc(calc_path)}</text>
</svg>
"""


def main() -> None:
    data = json.loads((ROOT / "data" / "platforms.json").read_text(encoding="utf-8"))
    monetization = json.loads((ROOT / "config" / "monetization.json").read_text(encoding="utf-8"))
    domain = monetization["brand"]["domain"].rstrip("/")
    domain_clean = domain.replace("https://", "").replace("http://", "")

    cat_map = {c["id"]: c for c in data["categories"]}
    plat_map = {p["id"]: p for p in data["platforms"]}

    CARDS_DIR.mkdir(parents=True, exist_ok=True)

    reddit_sections = [
        "# Faceless Reddit Value-Post Templates (Zero-Spam Data Breakdowns)\n",
        "> **Posting Rule**: Always deliver 100% of the math inside the Reddit post itself so readers get value without clicking anything. Put the interactive calculator link only once at the very end as an optional tool.\n",
    ]
    shorts_sections = [
        "# 12 Faceless TikTok / YouTube Shorts / Reels Screen-Recording Scripts\n",
        "> **Production Workflow ($0, 5 mins/video)**: Open the MarginStack comparison URL on your phone or resized browser window, record the screen while dragging the slider slowly, and generate free voiceover using Edge-TTS / CapCut / Clipchamp TTS.\n",
    ]
    social_hooks = [
        "# 30-Day Faceless X (Twitter) / Threads / LinkedIn & Pinterest Growth Calendar\n",
    ]

    day = 1
    for idx, (cid, pid1, pid2, subreddit, val_a, val_b) in enumerate(TOP_MATCHUPS, start=1):
        cat = cat_map[cid]
        p1, p2 = plat_map[pid1], plat_map[pid2]
        r1 = calculate_platform_cost(p1, cat, val_a, val_b)
        r2 = calculate_platform_cost(p2, cat, val_a, val_b)

        if r1["total_annual_cost"] <= r2["total_annual_cost"]:
            win_p, win_r = p1, r1
            lose_p, lose_r = p2, r2
        else:
            win_p, win_r = p2, r2
            lose_p, lose_r = p1, r1

        savings_yr = lose_r["total_annual_cost"] - win_r["total_annual_cost"]
        savings_3yr = savings_yr * 3.0
        calc_path = f"/compare/{pid1}-vs-{pid2}-calculator/"
        deep_url = f"{domain}{calc_path}?a={val_a}&b={val_b}"

        if cat["mode"] == "subscribers":
            scenario_desc = f"At {val_a:,} paid subscribers × ${val_b}/mo (${val_a*val_b:,}/mo gross)"
        elif cat["mode"] == "automation":
            scenario_desc = f"At {val_a:,} workflow runs/mo × {val_b} steps per workflow"
        else:
            scenario_desc = f"At ${val_a:,}/mo sales (${val_b} avg order price)"

        # 1. Generate SVG Infographic Card
        svg_name = f"{idx:02d}_{pid1}_vs_{pid2}.svg"
        (CARDS_DIR / svg_name).write_text(
            make_infographic_svg(
                badge=f"2027 {cat['short_name']} Fee Math",
                headline=f"{p1['name']} vs {p2['name']}",
                scenario_line=scenario_desc,
                loser_name=lose_p["name"],
                loser_annual=lose_r["total_annual_cost"],
                loser_tier=lose_r["tier_name"],
                winner_name=win_p["name"],
                winner_annual=win_r["total_annual_cost"],
                winner_tier=win_r["tier_name"],
                domain_label=domain_clean,
                calc_path=calc_path,
            ),
            encoding="utf-8",
        )

        # 2. Reddit Post
        reddit_sections.append(f"""---
## Post #{idx} — Target: `{subreddit}`
**Title:** I modeled the exact 1-year fee math for {p1['name']} vs {p2['name']} ({scenario_desc.lower()}) — here is the real take-home difference

**Body:**
A lot of pricing comparisons ignore stacked payment processor fees (2.9% + $0.30) or per-transaction fixed surcharges, so I ran the numbers across both platforms.

**Scenario modeled:** {scenario_desc}

- **{lose_p['name']} ({lose_r['tier_name']}):** `${lose_r['total_monthly_cost']:,.0f}/mo` in combined plan + transaction fees (**`${lose_r['total_annual_cost']:,.0f}/year`**)
- **{win_p['name']} ({win_r['tier_name']}):** `${win_r['total_monthly_cost']:,.0f}/mo` in combined plan + transaction fees (**`${win_r['total_annual_cost']:,.0f}/year`**)

**Net difference:** **{win_p['name']} keeps `${savings_yr:,.0f}/year` (`${savings_3yr:,.0f}` over 3 years) more in your pocket** at the exact same volume.

When `{lose_p['name']}` still makes sense: {lose_p['best_for']}.
When `{win_p['name']}` wins: {win_p['best_for']}.

If you want to test your own numbers/AOV, I put an interactive zero-signup slider online here: {deep_url}
""")

        # 3. Faceless Short-Form Video Script (30s)
        shorts_sections.append(f"""---
## Short #{idx}: {lose_p['name']} vs {win_p['name']} (${savings_yr:,.0f}/yr Fee Trap)
- **Screen Visual (0:00–0:04):** Show `{deep_url}` zoomed onto the red fee bar for **{lose_p['name']}**.
- **Voiceover Hook (0:00–0:05):** "If you use {lose_p['name']}, watch how much money silently disappears once you scale."
- **Screen Visual (0:05–0:18):** Drag the slider up to `{val_a:,}` ({scenario_desc}). Point cursor at the 1-Year total.
- **Voiceover Body (0:05–0:20):** "{scenario_desc}, {lose_p['name']} takes {lose_r['total_annual_cost']:,.0f} dollars a year in total fees. Now look right above it: {win_p['name']} on the {win_r['tier_name']} tier costs just {win_r['total_annual_cost']:,.0f} dollars a year—including card processing."
- **Screen Visual (0:20–0:28):** Highlight the green Winner Banner (`Save ${savings_yr:,.0f}/yr`).
- **Voiceover CTA (0:20–0:28):** "That's {savings_yr:,.0f} dollars a year back in your pocket for the exact same sales. Check your own stack free—link in bio."
""")

        # 4. Social Hooks (2-3 variations per matchup -> 30 days!)
        social_hooks.append(f"""### Day {day} (X / Threads / LinkedIn — Attach `{svg_name}`)
"{lose_p['name']} feels free on Day 1.

{scenario_desc}:
• {lose_p['name']}: ${lose_r['total_annual_cost']:,.0f}/yr in total fees
• {win_p['name']}: ${win_r['total_annual_cost']:,.0f}/yr in total fees

Switching puts +${savings_yr:,.0f}/yr (+${savings_3yr:,.0f} over 3 yrs) straight back into net profit.

Interactive slider to test your exact volume: {deep_url}"
""")
        day += 1

        if day <= 30:
            social_hooks.append(f"""### Day {day} (Pinterest Infographic Pin — Upload `{svg_name}`)
- **Pin Title:** {p1['name']} vs {p2['name']} Fee Calculator (2027 Pricing & Take-Home Pay)
- **Destination Link:** `{deep_url}`
- **Pin SEO Description:** Compare {p1['name']} vs {p2['name']} transaction fees, Stripe card processing costs, and break-even tiers in 2027. See how switching saves ${savings_yr:,.0f}/year at benchmark volume.
""")
            day += 1

    while day <= 30:
        p = data["platforms"][(day - 1) % len(data["platforms"])]
        cat = cat_map[p["category"]]
        res = calculate_platform_cost(p, cat, cat["input_a"]["default"], cat["input_b"]["default"])
        social_hooks.append(f"""### Day {day} (Quick Platform Fee Audit Post)
"Quick 2027 margin check on {p['name']}:

{p['summary']}

At benchmark {cat['short_name'].lower()} volume, your optimal tier is {res['tier_name']} at ${res['total_monthly_cost']:,.0f}/mo (${res['total_annual_cost']:,.0f}/yr).

Compare {p['name']} against every cheaper {cat['short_name'].lower()} alternative here:
{domain}/calculators/{p['id']}-fee-calculator/"
""")
        day += 1

    (OUT_DIR / "reddit_value_posts.md").write_text("\n".join(reddit_sections), encoding="utf-8")
    (OUT_DIR / "faceless_shorts_scripts.md").write_text("\n".join(shorts_sections), encoding="utf-8")
    (OUT_DIR / "30_day_social_calendar.md").write_text("\n".join(social_hooks), encoding="utf-8")
    print(f"Generated 12 SVG infographic cards + Reddit posts + Shorts scripts + 30-day social calendar in {OUT_DIR}")


if __name__ == "__main__":
    main()
