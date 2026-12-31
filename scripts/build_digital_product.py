#!/usr/bin/env python3
"""Builds the ready-to-sell $19 Digital Product bundle & ZIP for Gumroad / Payhip / Lemon Squeezy."""

from __future__ import annotations
import json
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "products" / "creator-margin-os-2027" / "bundle"
ZIP_PATH = ROOT / "products" / "Creator_Margin_OS_2027_Gumroad_Bundle.zip"


def build_breakeven_csv(data: dict) -> str:
    """Google Sheets & Excel compatible formula-driven fee comparison spreadsheet."""
    lines = [
        "PARAMETER,INPUT VALUE,NOTES,,,,",
        "Monthly Gross Revenue ($),5000,Change cell B2 in Google Sheets or Excel,,,,",
        "Average Sale / Subscription Price ($),25,Change cell B3 in Google Sheets or Excel,,,,",
        "Estimated Monthly Transactions,=ROUND(B2/B3;0) if locale uses semicolon else use =ROUND(B2/B3,0),Auto-calculated below,,,,",
        ",,,,,,",
        "Category,Platform,Tier Name,Fixed Monthly ($),Platform Fee %,Platform Fixed ($),Card Processing %,Card Fixed ($),Estimated Monthly Fees ($),Estimated Annual Fees ($),Net Monthly Payout ($),Effective Take Rate %",
    ]
    row_num = 7
    cat_names = {c["id"]: c["name"] for c in data["categories"]}
    for p in data["platforms"]:
        if p["category"] == "automation-ai":
            continue
        cat_label = cat_names.get(p["category"], p["category"])
        for t in p["tiers"]:
            # Standard Excel/Google Sheets formulas referencing $B$2 (Gross) and ROUND($B$2/$B$3,0) (Tx count)
            monthly_formula = (
                f"=D{row_num}+($B$2*(E{row_num}/100))+(ROUND($B$2/$B$3,0)*F{row_num})"
                f"+($B$2*(G{row_num}/100))+(ROUND($B$2/$B$3,0)*H{row_num})"
            )
            annual_formula = f"=I{row_num}*12"
            net_formula = f"=$B$2-I{row_num}"
            rate_formula = f"=(I{row_num}/$B$2)*100"
            lines.append(
                f'"{cat_label}","{p["name"]}","{t["name"]}",{t["monthly_fee"]},{t["platform_pct"]},{t["platform_fixed"]},'
                f'{t["processing_pct"]},{t["processing_fixed"]},"{monthly_formula}","{annual_formula}","{net_formula}","{rate_formula}"'
            )
            row_num += 1
    return "\n".join(lines) + "\n"


UNIT_ECONOMICS_CSV = """ASSUMPTION,VALUE,NOTES
Starting Active Customers / Subscribers,120,Edit B2
New Customers Acquired per Month,35,Edit B3
Monthly Customer Churn Rate (%),4.5,Edit B4
Average Monthly Price per Customer ($),29,Edit B5
Platform + Payment Processing Rate (%),3.5,Edit B6 (Use Tab 1 to find your exact stack rate)
Fixed Monthly SaaS & Hosting Overhead ($),85,Edit B7
Monthly Ad / Acquisition Spend ($),150,Edit B8
,,
Month,Active Customers,Gross MRR ($),Platform & Card Fees ($),Fixed SaaS Overhead ($),Acquisition Spend ($),Net Pre-Tax Profit ($),Profit Margin (%)
Month 1,=B2,"=B11*$B$5","=C11*($B$6/100)",=$B$7,=$B$8,"=C11-D11-E11-F11","=(G11/C11)*100"
Month 2,"=ROUND(B11*(1-$B$4/100)+$B$3,0)","=B12*$B$5","=C12*($B$6/100)",=$B$7,=$B$8,"=C12-D12-E12-F12","=(G12/C12)*100"
Month 3,"=ROUND(B12*(1-$B$4/100)+$B$3,0)","=B13*$B$5","=C13*($B$6/100)",=$B$7,=$B$8,"=C13-D13-E13-F13","=(G13/C13)*100"
Month 4,"=ROUND(B13*(1-$B$4/100)+$B$3,0)","=B14*$B$5","=C14*($B$6/100)",=$B$7,=$B$8,"=C14-D14-E14-F14","=(G14/C14)*100"
Month 5,"=ROUND(B14*(1-$B$4/100)+$B$3,0)","=B15*$B$5","=C15*($B$6/100)",=$B$7,=$B$8,"=C15-D15-E15-F15","=(G15/C15)*100"
Month 6,"=ROUND(B15*(1-$B$4/100)+$B$3,0)","=B16*$B$5","=C16*($B$6/100)",=$B$7,=$B$8,"=C16-D16-E16-F16","=(G16/C16)*100"
Month 7,"=ROUND(B16*(1-$B$4/100)+$B$3,0)","=B17*$B$5","=C17*($B$6/100)",=$B$7,=$B$8,"=C17-D17-E17-F17","=(G17/C17)*100"
Month 8,"=ROUND(B17*(1-$B$4/100)+$B$3,0)","=B18*$B$5","=C18*($B$6/100)",=$B$7,=$B$8,"=C18-D18-E18-F18","=(G18/C18)*100"
Month 9,"=ROUND(B18*(1-$B$4/100)+$B$3,0)","=B19*$B$5","=C19*($B$6/100)",=$B$7,=$B$8,"=C19-D19-E19-F19","=(G19/C19)*100"
Month 10,"=ROUND(B19*(1-$B$4/100)+$B$3,0)","=B20*$B$5","=C20*($B$6/100)",=$B$7,=$B$8,"=C20-D20-E20-F20","=(G20/C20)*100"
Month 11,"=ROUND(B20*(1-$B$4/100)+$B$3,0)","=B21*$B$5","=C21*($B$6/100)",=$B$7,=$B$8,"=C21-D21-E21-F21","=(G21/C21)*100"
Month 12,"=ROUND(B21*(1-$B$4/100)+$B$3,0)","=B22*$B$5","=C22*($B$6/100)",=$B$7,=$B$8,"=C22-D22-E22-F22","=(G22/C22)*100"
12-MONTH TOTAL,,=SUM(C11:C22),=SUM(D11:D22),=SUM(E11:E22),=SUM(F11:F22),=SUM(G11:G22),"=(G23/C23)*100"
"""


TAX_PAYOUT_LEDGER_CSV = """TAX RESERVE RATE (%),25,Adjust cell B1 to match your effective tax bracket,,,,
,,,,,,
Month (2027),Gross Sales ($),Refunds & Chargebacks ($),Platform & Processor Fees ($),SaaS & Tool Expenses ($),Net Operating Income ($),Tax Set-Aside Reserve ($),Spendable Founder Payout ($)
January,3200,80,195,79,"=B4-C4-D4-E4","=MAX(0,F4*($B$1/100))","=F4-G4"
February,3650,60,215,79,"=B5-C5-D5-E5","=MAX(0,F5*($B$1/100))","=F5-G5"
March,4100,95,238,79,"=B6-C6-D6-E6","=MAX(0,F6*($B$1/100))","=F6-G6"
April,4500,110,255,79,"=B7-C7-D7-E7","=MAX(0,F7*($B$1/100))","=F7-G7"
May,4900,75,274,79,"=B8-C8-D8-E8","=MAX(0,F8*($B$1/100))","=F8-G8"
June,5400,120,296,79,"=B9-C9-D9-E9","=MAX(0,F9*($B$1/100))","=F9-G9"
July,5800,90,312,79,"=B10-C10-D10-E10","=MAX(0,F10*($B$1/100))","=F10-G10"
August,6250,130,331,79,"=B11-C11-D11-E11","=MAX(0,F11*($B$1/100))","=F11-G11"
September,6700,105,350,79,"=B12-C12-D12-E12","=MAX(0,F12*($B$1/100))","=F12-G12"
October,7300,140,378,79,"=B13-C13-D13-E13","=MAX(0,F13*($B$1/100))","=F13-G13"
November,8500,160,425,79,"=B14-C14-D14-E14","=MAX(0,F14*($B$1/100))","=F14-G14"
December,9200,190,455,79,"=B15-C15-D15-E15","=MAX(0,F15*($B$1/100))","=F15-G15"
ANNUAL TOTAL,=SUM(B4:B15),=SUM(C4:C15),=SUM(D4:D15),=SUM(E4:E15),=SUM(F4:F15),=SUM(G4:G15),=SUM(H4:H15)
"""


PLAYBOOK_MD = """# The 2027 Zero-Leak Creator & Indie SaaS Margin Playbook

Welcome to the **2027 Creator & Indie SaaS Margin OS**.

Most creators, newsletter writers, course educators, and solo software founders lose **$2,000 to $12,000 per year** to legacy percentage-cut platforms simply because those platforms were "$0/month" on Day 1.

This playbook gives you the exact mathematical crossover rules and zero-downtime migration checklists to keep 94%–97% of every dollar you earn.

---

## 1. Quick-Start: How to Use the 3 Spreadsheets

1. **`01_29_Platform_Fee_BreakEven_Matrix_2027.csv`**
   - Open Google Sheets (`File -> Import -> Upload`) or Microsoft Excel.
   - Edit **Cell `B2`** (Monthly Gross Revenue) and **Cell `B3`** (Average Product or Subscription Price).
   - Every platform tier across Digital Products, Newsletters, Courses, E-Commerce, and Freelance Billing updates automatically.
2. **`02_Creator_and_MicroSaaS_Unit_Economics_Model.csv`**
   - Plug in your starting subscriber count, monthly growth, churn %, and the optimal fee rate from Sheet 1 to forecast 12-month net profit.
3. **`03_Monthly_Payout_and_Tax_Reserve_Ledger_2027.csv`**
   - Update once per month so quarterly taxes never catch you off guard.

---

## 2. The 6 Golden Break-Even Thresholds (2027 Edition)

| Niche | Start Here ($0 Revenue) | Upgrade Crossover Point | Winning Margin Stack |
|---|---|---|---|
| **Paid Newsletters** | Substack ($0 fixed, 10% cut) | **~$400/mo gross** (~40 subs at $10) | **Ghost ($29/mo)** or **Beehiiv Scale ($43/mo, 0% cut)** |
| **Digital Downloads** | Payhip Free (5%) or Lemon Squeezy (5%+$0.50) | **~$970/mo gross** | **Payhip Plus ($29/mo + 2%)** or **Stan Store ($29/mo, 0% cut)** -> **Payhip Pro ($99/mo, 0% cut)** above $3,500/mo |
| **Paid Communities** | Skool Hobby ($9/mo + 10% all-in) | **~$1,350/mo gross** | **Skool Pro ($99/mo, 0% platform markup)** |
| **Online Courses** | Podia Mover ($33/mo + 5%) or Teachable Starter | **~$100+/mo gross** | **Thinkific Basic ($36/mo, 0% fee)** or **Podia Shaker ($75/mo, 0% fee)** |
| **Workflow Automation** | Make.com Free (1k ops) / Zapier Free | **>1,500 multi-step runs/mo** | **Make.com Core/Pro ($9–$34/mo)** or **n8n Cloud ($20/mo per-execution)** |
| **Freelance Services** | Fiverr (20%) / Upwork (10%) for lead discovery | **Repeat retainers >$1,000** | **Contra (0% freelancer cut)** or **Wise Business Direct (~0.5%)** |

---

## 3. Zero-Churn Migration Checklist: Substack -> Beehiiv or Ghost

Because Substack connects directly to **your own Stripe account**, you own your customer billing relationships! You do **not** lose paid subscribers when migrating:

1. **Export Your List**: In Substack Settings -> Exports, download your complete ZIP archive (includes all free & paid subscriber emails + post HTML archives).
2. **Connect the Exact Same Stripe Account**: Inside Beehiiv (Scale plan) or Ghost (Pro), connect the **same Stripe account** currently linked to Substack.
3. **Run Paid Subscription Import**: Map existing active Stripe subscription IDs before disconnecting Substack's webhook cut. (Both Beehiiv and Ghost offer free concierge migration teams above $1k–$2k/mo MRR who perform this step for you.)
4. **301 Redirect & Custom Domain**: If using a custom domain, update DNS records (`CNAME` / `A`) during low-traffic weekend hours; publish one final "We upgraded our reader experience" welcome post.

---

## 4. High-Margin Checkout Setup: Gumroad -> Lemon Squeezy or Payhip

1. **Audit Your Average Order Value (AOV)**:
   - On a **$15 template**, Gumroad's `10% + $0.50` + `2.9% + $0.30` processing takes **$2.74 (18.2%)**!
   - Switching to **Lemon Squeezy (`5% + $0.50` MoR)** drops that fee to **$1.25 (8.3%)**—instantly doubling your margin buffer while keeping global EU/US sales tax compliance automated.
2. **Keep Legacy Gumroad Discover Active (Optional)**:
   - Leave a secondary listing on Gumroad purely to capture passive Gumroad Discover marketplace buyers, while pointing **100% of your own website, YouTube, X, newsletter, and social bio links** to your low-fee checkout!
3. **Add a 1-Click Order Bump**:
   - Both Payhip and Lemon Squeezy support checkout order bumps. Adding a $9 quick-start checklist bump typically converts 18%–28% of buyers, completely covering all payment processing fees on the entire cart!

---

## 5. Cutting Automation Bills by 80%: Zapier -> Make.com / n8n

1. Sort your active Zaps by **Monthly Task Consumption** (usually 20% of Zaps consume 85% of your bill).
2. Any workflow with **5+ steps, loops, or AI prompt chains** running >1,000 times/month should move first:
   - Move standard SaaS-to-SaaS multi-step flows to **Make.com** ($9–$16/mo for 10,000 operations).
   - Move heavy webhook + LLM agent + scraping loops to **n8n Cloud** ($20/mo for 2,500 complete workflow runs regardless of node count).
3. Keep Zapier strictly for low-volume edge triggers (<100 runs/mo) where an exclusive connector saves manual work.
"""


def main() -> None:
    data = json.loads((ROOT / "data" / "platforms.json").read_text(encoding="utf-8"))
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    f1 = OUT_DIR / "01_29_Platform_Fee_BreakEven_Matrix_2027.csv"
    f2 = OUT_DIR / "02_Creator_and_MicroSaaS_Unit_Economics_Model.csv"
    f3 = OUT_DIR / "03_Monthly_Payout_and_Tax_Reserve_Ledger_2027.csv"
    f4 = OUT_DIR / "04_Zero_Leak_Platform_Migration_Playbook_2027.md"

    f1.write_text(build_breakeven_csv(data), encoding="utf-8")
    f2.write_text(UNIT_ECONOMICS_CSV, encoding="utf-8")
    f3.write_text(TAX_PAYOUT_LEDGER_CSV, encoding="utf-8")
    f4.write_text(PLAYBOOK_MD, encoding="utf-8")

    with zipfile.ZipFile(ZIP_PATH, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for file_path in sorted(OUT_DIR.iterdir()):
            zf.write(file_path, arcname=f"Creator_Margin_OS_2027/{file_path.name}")

    print(f"Created digital product bundle in {OUT_DIR} and packaged {ZIP_PATH}")


if __name__ == "__main__":
    main()
