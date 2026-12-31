# MarginStack — 2027 Creator & SaaS Fee Calculator Engine

Zero-dependency Programmatic SEO static web application + Digital Product generator + Faceless Social Traffic generator.

## Quick Commands

```bash
# 1. Build 218+ static SEO pages, sitemap.xml, and llms.txt into ./dist
python3 build.py

# 2. Build the $19 Gumroad / Lemon Squeezy Digital Product ZIP bundle
python3 scripts/build_digital_product.py

# 3. Generate 12 SVG Infographic Cards + Reddit Threads + Shorts Scripts + 30-Day Social Calendar
python3 scripts/generate_traffic_assets.py

# 4. Verify all internal links, JSON-LD schemas, XML sitemaps, and product archives
python3 scripts/verify_site.py

# 5. Preview locally at http://localhost:8080
python3 -m http.server 8080 --directory dist
```

## Customization & Monetization

Edit **`config/monetization.json`** to configure:
- Your live domain (`brand.domain`)
- Affiliate referral URLs (`affiliate_links.<platform>.url`)
- Your Gumroad / Payhip / Lemon Squeezy product checkout URL (`digital_product.gumroad_url_override`)
- Optional Google Analytics (`google_analytics_id`), Plausible (`plausible_domain`), or Google AdSense (`google_adsense_client_id`)

Then re-run `python3 build.py` (or push to GitHub for automatic $0 deployment via Cloudflare Pages or GitHub Pages).
