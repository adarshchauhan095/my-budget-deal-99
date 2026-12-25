#!/usr/bin/env python3
"""Static site generator for My Budget Deal 99.

Zero external dependencies. Reads data/products.json and generates:
- index.html
- products/<slug>/index.html
- category/<categorySlug>/index.html (only for non-empty categories)
- about/index.html
- privacy/index.html
- contact/index.html
- 404.html
- sitemap.xml
- robots.txt
"""

from __future__ import annotations

import html
import json
import shutil
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "products.json"
SITE_SUBPATH = "/my-budget-deal-99"

ICON_LOGO = (
    '<svg class="brand-mark" viewBox="0 0 64 64" aria-hidden="true">'
    '<rect width="64" height="64" rx="14" fill="#18181b"/>'
    '<path d="M18 22h28l-3 26H21l-3-26z" fill="none" stroke="#f59e0b" stroke-width="4" stroke-linejoin="round"/>'
    '<path d="M24 22v-3a8 8 0 0 1 16 0v3" fill="none" stroke="#ffffff" stroke-width="4" stroke-linecap="round"/>'
    '<circle cx="32" cy="36" r="4.5" fill="#f59e0b"/>'
    "</svg>"
)

ICON_SEARCH = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
    'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/></svg>'
)

ICON_MENU = (
    '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" '
    'stroke-width="2" stroke-linecap="round" aria-hidden="true">'
    '<path d="M4 7h16M4 12h16M4 17h16"/></svg>'
)

ICON_EXTERNAL = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" '
    'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M15 3h6v6"/><path d="M10 14 21 3"/>'
    '<path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/></svg>'
)

ICON_KITCHEN = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" '
    'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M7 9h10l-1 9a2 2 0 0 1-2 2h-4a2 2 0 0 1-2-2L7 9Z"/>'
    '<path d="M6 9h12"/><path d="M9 5h6l1 4H8l1-4Z"/><path d="M12 12v4"/></svg>'
)

ICON_HOME = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" '
    'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M4 13v-2a2 2 0 0 1 2-2h12a2 2 0 0 1 2 2v2"/>'
    '<path d="M2 13a2 2 0 0 1 2 2v3h16v-3a2 2 0 1 1 4 0v2"/>'
    '<path d="M5 18v2M19 18v2"/><path d="M7 13h10"/></svg>'
)

ICON_TAG = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" '
    'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M20.6 13.4 13.4 20.6a2 2 0 0 1-2.8 0L2 12V2h10l8.6 8.6a2 2 0 0 1 0 2.8Z"/>'
    '<circle cx="7.5" cy="7.5" r="1.5"/></svg>'
)

ICON_IG = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
    'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<rect width="20" height="20" x="2" y="2" rx="5"/><circle cx="12" cy="12" r="4"/>'
    '<circle cx="17.5" cy="6.5" r="0.8" fill="currentColor" stroke="none"/></svg>'
)

ICON_YT = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
    'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<rect width="20" height="14" x="2" y="5" rx="4"/><path d="m10 9 5 3-5 3V9Z"/></svg>'
)

ICON_TG = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
    'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="m22 2-7 20-4-9-9-4Z"/><path d="M22 2 11 13"/></svg>'
)


def e(text: str) -> str:
    return html.escape(str(text), quote=True)


def cat_visual_class(slug: str) -> str:
    if slug == "kitchen":
        return "kitchen"
    if slug == "home":
        return "home"
    return "other"


def cat_icon(slug: str) -> str:
    if slug == "kitchen":
        return ICON_KITCHEN
    if slug == "home":
        return ICON_HOME
    return ICON_TAG


def write_file(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def json_ld_script(data: dict) -> str:
    serialized = json.dumps(data, ensure_ascii=False, indent=2).replace("</", "<\\/")
    return f'<script type="application/ld+json">\n{serialized}\n</script>'


def render_shell(
    *,
    site: dict,
    active_categories: list[dict],
    title: str,
    description: str,
    canonical_path: str,
    prefix: str,
    body_html: str,
    active_nav: str = "",
    og_type: str = "website",
    extra_head: str = "",
    robots: str = "index, follow",
) -> str:
    canonical_url = site["baseUrl"].rstrip("/") + canonical_path
    disclosure = e(site["disclosure"])
    site_name = e(site["name"])

    nav_items = [
        ("home", "All Deals", f"{prefix}"),
    ]
    for cat in active_categories:
        nav_items.append((f"cat:{cat['slug']}", cat["name"], f"{prefix}category/{cat['slug']}/"))
    nav_items.append(("about", "About", f"{prefix}about/"))
    nav_items.append(("contact", "Contact", f"{prefix}contact/"))

    nav_links = []
    for key, label, href in nav_items:
        current = ' aria-current="page"' if key == active_nav else ""
        # prefix "" for root homepage link should be "./"
        safe_href = href if href else "./"
        nav_links.append(f'<a href="{e(safe_href)}"{current}>{e(label)}</a>')

    footer_cat_links = "\n".join(
        f'<li><a href="{e(prefix)}category/{e(cat["slug"])}/">{e(cat["name"])}</a></li>'
        for cat in active_categories
    )

    home_href = prefix if prefix else "./"
    socials = site["socials"]

    return f"""<!DOCTYPE html>
<html lang="en-IN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(title)}</title>
  <meta name="description" content="{e(description)}">
  <meta name="robots" content="{e(robots)}">
  <link rel="canonical" href="{e(canonical_url)}">
  <link rel="icon" type="image/svg+xml" href="{e(prefix)}assets/favicon.svg">
  <meta property="og:site_name" content="{site_name}">
  <meta property="og:type" content="{e(og_type)}">
  <meta property="og:title" content="{e(title)}">
  <meta property="og:description" content="{e(description)}">
  <meta property="og:url" content="{e(canonical_url)}">
  <meta name="twitter:card" content="summary">
  <meta name="twitter:title" content="{e(title)}">
  <meta name="twitter:description" content="{e(description)}">
  <meta name="theme-color" content="#18181b">
  <link rel="stylesheet" href="{e(prefix)}assets/styles.css">
  {extra_head}
</head>
<body>
  <a class="skip-link" href="#main-content">Skip to main content</a>
  <div class="disclosure-bar" role="note" aria-label="Affiliate disclosure">
    <div class="container">
      <p>{disclosure}</p>
    </div>
  </div>
  <header class="site-header">
    <div class="container header-inner">
      <a class="brand" href="{e(home_href)}">
        {ICON_LOGO}
        <span>{site_name}</span>
      </a>
      <button class="nav-toggle" type="button" aria-label="Toggle navigation" aria-expanded="false" aria-controls="site-nav">
        {ICON_MENU}
      </button>
      <nav id="site-nav" class="site-nav" aria-label="Primary navigation">
        {"".join(nav_links)}
      </nav>
    </div>
  </header>

  <main id="main-content">
    {body_html}
  </main>

  <footer class="site-footer">
    <div class="container">
      <div class="footer-grid">
        <div>
          <div class="footer-brand">{site_name}</div>
          <p class="footer-text">Roz ke kaam ke useful Amazon products — seedhi jaankari, bina fake price aur bina fake rating ke.</p>
        </div>
        <div>
          <h3>Categories</h3>
          <ul class="footer-links">
            <li><a href="{e(home_href)}">All Deals</a></li>
            {footer_cat_links}
          </ul>
        </div>
        <div>
          <h3>Info</h3>
          <ul class="footer-links">
            <li><a href="{e(prefix)}about/">About</a></li>
            <li><a href="{e(prefix)}privacy/">Privacy Policy</a></li>
            <li><a href="{e(prefix)}contact/">Contact</a></li>
          </ul>
        </div>
        <div>
          <h3>Follow Us</h3>
          <ul class="footer-links">
            <li><a href="{e(socials['instagram'])}" target="_blank" rel="noopener noreferrer">{ICON_IG}<span>Instagram</span></a></li>
            <li><a href="{e(socials['youtube'])}" target="_blank" rel="noopener noreferrer">{ICON_YT}<span>YouTube</span></a></li>
            <li><a href="{e(socials['telegram'])}" target="_blank" rel="noopener noreferrer">{ICON_TG}<span>Telegram</span></a></li>
          </ul>
        </div>
      </div>
      <div class="footer-bottom">
        <p class="footer-disclosure">{disclosure}</p>
        <p>&copy; {date.today().year} {site_name}. Product names aur trademarks unke respective owners ke hain.</p>
      </div>
    </div>
  </footer>
  <script src="{e(prefix)}assets/app.js" defer></script>
</body>
</html>
"""


def render_product_card(product: dict, prefix: str) -> str:
    slug = product["slug"]
    cat_slug = product["categorySlug"]
    vclass = cat_visual_class(cat_slug)
    detail_url = f"{prefix}products/{slug}/"
    cat_url = f"{prefix}category/{cat_slug}/"
    search_blob = " ".join(
        [
            product["name"],
            product["brand"],
            product["category"],
            product["shortBenefit"],
            product.get("searchKeywords", ""),
        ]
    ).lower()

    return f"""<article class="product-card" data-product-card data-category="{e(cat_slug)}" data-search="{e(search_blob)}">
  <a class="card-visual card-visual--{vclass}" href="{e(detail_url)}" aria-label="{e(product['name'])} details dekhein">
    <span class="card-icon">{cat_icon(cat_slug)}</span>
    <span class="card-tag">{e(product.get('cardTag', product['category']))}</span>
  </a>
  <div class="card-body">
    <a class="badge badge--{vclass}" href="{e(cat_url)}">{e(product['category'])}</a>
    <h3 class="card-title"><a href="{e(detail_url)}">{e(product['name'])}</a></h3>
    <p class="card-benefit">{e(product['shortBenefit'])}</p>
    <div class="card-actions">
      <a class="btn btn-amazon" href="{e(product['affiliateUrl'])}" target="_blank" rel="nofollow sponsored noopener">
        <span>Amazon par dekho</span>{ICON_EXTERNAL}
      </a>
      <a class="btn btn-secondary" href="{e(detail_url)}">Details aur FAQ dekhein</a>
      <p class="ad-note">#ad • Price &amp; availability Amazon par check karein.</p>
    </div>
  </div>
</article>"""


def build_homepage(site: dict, products: list[dict], active_categories: list[dict]) -> str:
    counts: dict[str, int] = {}
    for p in products:
        counts[p["categorySlug"]] = counts.get(p["categorySlug"], 0) + 1

    chips = [
        f'<button type="button" class="chip active" aria-pressed="true" data-filter-chip="all">All <span class="chip-count">({len(products)})</span></button>'
    ]
    for cat in site["allCategories"]:
        c = counts.get(cat["slug"], 0)
        count_html = f' <span class="chip-count">({c})</span>' if c > 0 else ""
        chips.append(
            f'<button type="button" class="chip" aria-pressed="false" data-filter-chip="{e(cat["slug"])}">{e(cat["name"])}{count_html}</button>'
        )

    cards_html = "\n".join(render_product_card(p, "") for p in products)

    schema = json_ld_script(
        {
            "@context": "https://schema.org",
            "@type": "WebSite",
            "name": site["name"],
            "url": site["baseUrl"].rstrip("/") + "/",
            "description": "Useful Amazon kitchen aur home deals — honest Hindi+English guide bina fake price aur bina fake rating ke.",
        }
    )

    body = f"""<section class="hero">
  <div class="container hero-inner">
    <span class="eyebrow">My Budget Deal 99</span>
    <h1>Kaam Ke Amazon Deals, Seedhi Hindi + English Guide</h1>
    <p class="hero-lead">Pyaaz kaatne ki machine se lekar sofa cover waterproof options tak — har product ki saaf detail, fayde aur FAQ. Price aur stock hamesha Amazon par check karein.</p>
    <div class="search-box" role="search">
      <label class="sr-only" for="product-search">Products search karein</label>
      {ICON_SEARCH}
      <input id="product-search" class="search-input" type="search" placeholder="Search: chopper, sofa cover, pet cover..." autocomplete="off">
      <button id="search-clear" class="search-clear" type="button" aria-label="Search clear karein">&times;</button>
    </div>
    <div class="chip-row" role="group" aria-label="Category filters">
      {"".join(chips)}
    </div>
  </div>
</section>

<section class="section">
  <div class="container">
    <div class="section-head">
      <h2>Curated Products</h2>
      <p id="result-count" class="result-count">{len(products)} products</p>
    </div>
    <div class="product-grid">
      {cards_html}
    </div>
    <div id="empty-state" class="empty-state" hidden>
      <h3 id="empty-title">Is category me abhi koi product listed nahi hai</h3>
      <p id="empty-text">Abhi sirf verified active deals hi dikhai ja rahi hain.</p>
      <button id="reset-filters" type="button" class="btn btn-secondary">Sabhi Products Dekhein</button>
    </div>

    <div class="trust-grid" aria-label="Hamari policy">
      <div class="trust-card">
        <h3>Koi Fixed Price Nahi</h3>
        <p>Amazon par price aur offers roz badalte hain, isliye yahan purana ya galat price nahi likha jata.</p>
      </div>
      <div class="trust-card">
        <h3>Koi Fake Rating Nahi</h3>
        <p>Asli buyer reviews aur star ratings seedha Amazon product page par hi dekhein.</p>
      </div>
      <div class="trust-card">
        <h3>Seedhe Official Links</h3>
        <p>Har 'Amazon par dekho' button seedha official Amazon affiliate link par khulta hai.</p>
      </div>
    </div>
  </div>
</section>"""

    return render_shell(
        site=site,
        active_categories=active_categories,
        title="My Budget Deal 99 – Useful Kitchen & Home Amazon Deals India",
        description="My Budget Deal 99 par useful Amazon kitchen aur home products ki saaf Hinglish guide — electric chopper, waterproof sofa cover, recliner pet cover aur FAQ. Price Amazon par check karein.",
        canonical_path="/",
        prefix="",
        body_html=body,
        active_nav="home",
        extra_head=schema,
    )


def build_category_page(
    site: dict,
    category: dict,
    cat_products: list[dict],
    active_categories: list[dict],
) -> str:
    prefix = "../../"
    cards_html = "\n".join(render_product_card(p, prefix) for p in cat_products)
    canonical_path = f"/category/{category['slug']}/"

    breadcrumbs_ld = json_ld_script(
        {
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": site["name"], "item": site["baseUrl"].rstrip("/") + "/"},
                {"@type": "ListItem", "position": 2, "name": category["name"], "item": site["baseUrl"].rstrip("/") + canonical_path},
            ],
        }
    )

    body = f"""<section class="page-hero">
  <div class="container">
    <nav class="breadcrumbs" aria-label="Breadcrumb">
      <a href="../../">All Deals</a>
      <span aria-hidden="true">/</span>
      <span>{e(category['name'])}</span>
    </nav>
    <h1>{e(category['name'])} Deals</h1>
    <p>{e(category['description'])}</p>
  </div>
</section>

<section class="section">
  <div class="container">
    <div class="section-head">
      <h2>{e(category['name'])} Products</h2>
      <p class="result-count">{len(cat_products)} {("product" if len(cat_products) == 1 else "products")}</p>
    </div>
    <div class="product-grid">
      {cards_html}
    </div>
  </div>
</section>"""

    return render_shell(
        site=site,
        active_categories=active_categories,
        title=f"{category['name']} Deals – {site['name']}",
        description=f"{category['name']} ke useful Amazon products ki Hindi+English guide, fayde aur FAQ. Latest price aur availability Amazon par check karein.",
        canonical_path=canonical_path,
        prefix=prefix,
        body_html=body,
        active_nav=f"cat:{category['slug']}",
        extra_head=breadcrumbs_ld,
    )


def build_product_page(
    site: dict,
    product: dict,
    all_products: list[dict],
    active_categories: list[dict],
) -> str:
    prefix = "../../"
    slug = product["slug"]
    cat_slug = product["categorySlug"]
    vclass = cat_visual_class(cat_slug)
    canonical_path = f"/products/{slug}/"
    product_url = site["baseUrl"].rstrip("/") + canonical_path

    # JSON-LD Product schema strictly WITHOUT fake price or fake rating/review
    product_ld = {
        "@context": "https://schema.org",
        "@type": "Product",
        "name": product["name"],
        "description": product["seoDescription"],
        "category": product["category"],
        "brand": {
            "@type": "Brand",
            "name": product["brand"],
        },
        "url": product_url,
    }

    breadcrumb_ld = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": site["name"], "item": site["baseUrl"].rstrip("/") + "/"},
            {"@type": "ListItem", "position": 2, "name": product["category"], "item": f"{site['baseUrl'].rstrip('/')}/category/{cat_slug}/"},
            {"@type": "ListItem", "position": 3, "name": product["name"], "item": product_url},
        ],
    }

    extra_head = json_ld_script(product_ld) + "\n  " + json_ld_script(breadcrumb_ld)

    benefits_html = "\n".join(f"<li>{e(item)}</li>" for item in product["benefits"])
    best_for_html = "\n".join(f"<li>{e(item)}</li>" for item in product["bestFor"])
    how_to_html = "\n".join(f"<li>{e(item)}</li>" for item in product["howToUse"])
    check_html = "\n".join(f"<li>{e(item)}</li>" for item in product["checkBeforeBuying"])

    faqs_html = "\n".join(
        f"""<details class="faq-item">
  <summary>{e(faq['q'])}</summary>
  <p>{e(faq['a'])}</p>
</details>"""
        for faq in product["faqs"]
    )

    related = [p for p in all_products if p["slug"] != slug][:3]
    related_html = ""
    if related:
        related_cards = "\n".join(render_product_card(p, prefix) for p in related)
        related_html = f"""<section aria-labelledby="related-heading">
  <div class="section-head">
    <h2 id="related-heading">Aur Useful Products</h2>
  </div>
  <div class="product-grid">
    {related_cards}
  </div>
</section>"""

    body = f"""<section class="section">
  <div class="container">
    <nav class="breadcrumbs" aria-label="Breadcrumb">
      <a href="../../">All Deals</a>
      <span aria-hidden="true">/</span>
      <a href="../../category/{e(cat_slug)}/">{e(product['category'])}</a>
      <span aria-hidden="true">/</span>
      <span>{e(product['shortName'])}</span>
    </nav>

    <article class="product-hero">
      <div class="product-meta-row">
        <a class="badge badge--{vclass}" href="../../category/{e(cat_slug)}/">{e(product['category'])}</a>
        <span class="badge badge--brand">Brand: {e(product['brand'])}</span>
        <span class="badge badge--brand">{e(product.get('cardTag', product['category']))}</span>
      </div>
      <h1>{e(product['name'])}</h1>
      <p class="product-intro">{e(product['intro'])}</p>
      <div class="disclosure-inline" role="note">
        {e(site['disclosure'])}
      </div>
      <div class="cta-row">
        <a class="btn btn-amazon btn-lg" href="{e(product['affiliateUrl'])}" target="_blank" rel="nofollow sponsored noopener">
          <span>Amazon par dekho</span>{ICON_EXTERNAL}
        </a>
        <p class="detail-note">Exact price, size/specs, delivery date aur reviews Amazon par check karein.</p>
      </div>
    </article>

    <div class="detail-grid">
      <section class="content-card">
        <h2>Fayde (Key Benefits)</h2>
        <ul class="clean-list">
          {benefits_html}
        </ul>
      </section>
      <section class="content-card">
        <h2>Kiske Liye Hai?</h2>
        <ul class="clean-list">
          {best_for_html}
        </ul>
      </section>
      <section class="content-card">
        <h2>Kaise Use Karein?</h2>
        <ol class="clean-list">
          {how_to_html}
        </ol>
      </section>
      <section class="content-card">
        <h2>Kharidne Se Pehle Amazon Par Kya Check Karein?</h2>
        <ul class="clean-list">
          {check_html}
        </ul>
      </section>
    </div>

    <section class="faq-section" aria-labelledby="faq-heading">
      <h2 id="faq-heading">Aam Sawal (FAQ)</h2>
      {faqs_html}
    </section>

    <section class="bottom-cta">
      <h2>Latest Price aur Stock Check Karein</h2>
      <p>{e(product['name'])} ki taaza availability, current price aur buyer reviews seedha Amazon par dekhein.</p>
      <a class="btn btn-amazon btn-lg" href="{e(product['affiliateUrl'])}" target="_blank" rel="nofollow sponsored noopener">
        <span>Amazon par dekho</span>{ICON_EXTERNAL}
      </a>
      <p class="ad-note">{e(site['disclosure'])}</p>
    </section>

    {related_html}
  </div>
</section>"""

    return render_shell(
        site=site,
        active_categories=active_categories,
        title=product["seoTitle"],
        description=product["seoDescription"],
        canonical_path=canonical_path,
        prefix=prefix,
        body_html=body,
        active_nav=f"cat:{cat_slug}",
        og_type="product",
        extra_head=extra_head,
    )


def build_about_page(site: dict, active_categories: list[dict]) -> str:
    prefix = "../"
    body = f"""<section class="page-hero">
  <div class="container">
    <nav class="breadcrumbs" aria-label="Breadcrumb">
      <a href="../">All Deals</a>
      <span aria-hidden="true">/</span>
      <span>About</span>
    </nav>
    <h1>About {e(site['name'])}</h1>
    <p>Instagram Reels aur YouTube Shorts ke saath ab seedhi Google search-friendly deals guide — taaki aapko kharidne se pehle sahi jaankari mile.</p>
  </div>
</section>

<section class="section">
  <div class="container">
    <div class="prose-card">
      <h2>Hum Kya Karte Hain?</h2>
      <p><strong>{e(site['name'])}</strong> par hum roz ke kaam aane wale useful Amazon products ko simple Hindi + English (Hinglish) me samjhate hain — unke fayde, kiske liye sahi hain, kaise use karein, aur order karne se pehle Amazon par kya check karna chahiye.</p>

      <h2>Hamari Imandari Ki Policy</h2>
      <ul>
        <li><strong>Fixed price nahi likhte:</strong> Amazon par price, coupon aur bank offers badalte rehte hain, isliye galat ya purana price dikhane ke bajay hum hamesha Amazon par check karne ko kehte hain.</li>
        <li><strong>Fake rating ya review nahi:</strong> Hum koi bhi nakli star rating ya fake customer review nahi lagate.</li>
        <li><strong>Sirf asli listed products:</strong> Yahan sirf wahi products add hote hain jinka official Amazon affiliate link available hai. Khaali categories ke liye fake "coming soon" pages nahi banate.</li>
      </ul>

      <h2>Amazon Affiliate Disclosure</h2>
      <p>{e(site['disclosure'])}</p>
      <p>Jab aap hamare Amazon affiliate link par click karke kuch kharidte hain, to hume Amazon ki taraf se chhota commission mil sakta hai — isse aapke product price par koi extra charge nahi lagta.</p>
    </div>
  </div>
</section>"""

    return render_shell(
        site=site,
        active_categories=active_categories,
        title=f"About – {site['name']}",
        description=f"{site['name']} ke baare me jaanein — humari Amazon affiliate policy, honest Hinglish product guides aur no fake price/rating commitment.",
        canonical_path="/about/",
        prefix=prefix,
        body_html=body,
        active_nav="about",
    )


def build_privacy_page(site: dict, active_categories: list[dict]) -> str:
    prefix = "../"
    body = f"""<section class="page-hero">
  <div class="container">
    <nav class="breadcrumbs" aria-label="Breadcrumb">
      <a href="../">All Deals</a>
      <span aria-hidden="true">/</span>
      <span>Privacy Policy</span>
    </nav>
    <h1>Privacy Policy</h1>
    <p>Last updated: {date.today().isoformat()}</p>
  </div>
</section>

<section class="section">
  <div class="container">
    <div class="prose-card">
      <h2>Simple Static Website</h2>
      <p><strong>{e(site['name'])}</strong> ek static HTML/CSS/JS website hai jo GitHub Pages par host ki gayi hai. Is website par koi login, account signup, payment checkout ya backend contact form nahi hai jo aapka personal data store kare.</p>

      <h2>Cookies &amp; Tracking</h2>
      <p>Hum khud koi advertising cookie, third-party analytics script ya paid tracking pixel run nahi karte. Search aur category filter aapke browser me locally kaam karte hain — aapka search text kisi server par nahi bheja jata.</p>

      <h2>Amazon Affiliate Links</h2>
      <p>Is website par diye gaye <strong>'Amazon par dekho'</strong> links official Amazon affiliate links hain. {e(site['disclosure'])}</p>
      <p>Jab aap kisi external link (Amazon, Instagram, YouTube ya Telegram) par click karte hain, to us platform ki apni privacy policy aur cookies lagu hoti hain.</p>

      <h2>Hosting Logs</h2>
      <p>Kyunki ye site GitHub Pages par hosted hai, standard web request logs (jaise IP address ya browser type) GitHub ki apni privacy policy ke tahat process ho sakte hain.</p>

      <h2>Sawal Ya Update Ke Liye</h2>
      <p>Privacy policy se juda koi sawal ho to hamare <a href="../contact/">Contact page</a> par diye gaye official social channels ke zariye sampark karein.</p>
    </div>
  </div>
</section>"""

    return render_shell(
        site=site,
        active_categories=active_categories,
        title=f"Privacy Policy – {site['name']}",
        description=f"{site['name']} ki Privacy Policy — static site, no personal data collection, aur Amazon Associates disclosure ki jaankari.",
        canonical_path="/privacy/",
        prefix=prefix,
        body_html=body,
    )


def build_contact_page(site: dict, active_categories: list[dict]) -> str:
    prefix = "../"
    socials = site["socials"]
    body = f"""<section class="page-hero">
  <div class="container">
    <nav class="breadcrumbs" aria-label="Breadcrumb">
      <a href="../">All Deals</a>
      <span aria-hidden="true">/</span>
      <span>Contact</span>
    </nav>
    <h1>Contact {e(site['name'])}</h1>
    <p>Kisi product link ki shikayat, sawal ya daily deals update ke liye seedha hamare official channels par message ya follow karein.</p>
  </div>
</section>

<section class="section">
  <div class="container">
    <div class="prose-card">
      <h2>Official Social Channels</h2>
      <p>Is static site par fake contact form nahi lagaya gaya hai. Aap neeche diye gaye official channels par humse seedha jud sakte hain:</p>

      <div class="social-cards">
        <a class="social-card" href="{e(socials['instagram'])}" target="_blank" rel="noopener noreferrer">
          <strong>Instagram</strong>
          <span>@mybudgetdeal99</span>
        </a>
        <a class="social-card" href="{e(socials['youtube'])}" target="_blank" rel="noopener noreferrer">
          <strong>YouTube</strong>
          <span>@MyBudgetDeal99</span>
        </a>
        <a class="social-card" href="{e(socials['telegram'])}" target="_blank" rel="noopener noreferrer">
          <strong>Telegram</strong>
          <span>t.me/budgetdeal99</span>
        </a>
      </div>

      <h2>Order Ya Delivery Support Ke Liye</h2>
      <p>Agar aapne Amazon par koi order place kiya hai aur return, refund, warranty ya delivery ke baare me help chahiye, to seedha Amazon app/website ke <strong>Your Orders</strong> section se customer support ko contact karein. Hum direct seller nahi hain.</p>
    </div>
  </div>
</section>"""

    return render_shell(
        site=site,
        active_categories=active_categories,
        title=f"Contact – {site['name']}",
        description=f"{site['name']} se Instagram, YouTube aur Telegram par sampark karein.",
        canonical_path="/contact/",
        prefix=prefix,
        body_html=body,
        active_nav="contact",
    )


def build_404_page(site: dict, active_categories: list[dict]) -> str:
    # Absolute subpath ensures 404.html loads CSS/JS/links correctly from any broken URL depth on GitHub Pages
    prefix = f"{SITE_SUBPATH}/"
    cat_buttons = "\n".join(
        f'<a class="btn btn-secondary" href="{e(prefix)}category/{e(cat["slug"])}/">{e(cat["name"])} Deals</a>'
        for cat in active_categories
    )
    body = f"""<section class="section">
  <div class="container">
    <div class="error-wrap">
      <div class="error-code">404</div>
      <h1>Ye Page Nahi Mila</h1>
      <p>Shayad link purana hai ya URL me typo ho gaya hai. Neeche se homepage ya active category par wapas jayein.</p>
      <div class="error-actions">
        <a class="btn btn-amazon" href="{e(prefix)}">Homepage Par Jayein</a>
        {cat_buttons}
      </div>
    </div>
  </div>
</section>"""

    return render_shell(
        site=site,
        active_categories=active_categories,
        title=f"Page Not Found (404) – {site['name']}",
        description="Maaf kijiye, ye page nahi mila. My Budget Deal 99 homepage par wapas jayein.",
        canonical_path="/404.html",
        prefix=prefix,
        body_html=body,
        robots="noindex, follow",
    )


def build_sitemap(site: dict, products: list[dict], active_categories: list[dict]) -> str:
    base = site["baseUrl"].rstrip("/")
    today = date.today().isoformat()
    urls = [
        (f"{base}/", today, "1.0"),
    ]
    for cat in active_categories:
        urls.append((f"{base}/category/{cat['slug']}/", today, "0.8"))
    for p in products:
        urls.append((f"{base}/products/{p['slug']}/", p.get("dateAdded", today), "0.9"))
    for page in ("about", "privacy", "contact"):
        urls.append((f"{base}/{page}/", today, "0.5"))

    entries = "\n".join(
        f"""  <url>
    <loc>{e(loc)}</loc>
    <lastmod>{e(lastmod)}</lastmod>
    <priority>{e(priority)}</priority>
  </url>"""
        for loc, lastmod, priority in urls
    )

    return f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{entries}
</urlset>
"""


def build_robots(site: dict) -> str:
    base = site["baseUrl"].rstrip("/")
    return f"""User-agent: *
Allow: /

Sitemap: {base}/sitemap.xml
"""


def main() -> None:
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    site = data["site"]
    products = data["products"]

    # Determine only non-empty categories for navigation & category pages
    by_cat: dict[str, list[dict]] = {}
    for p in products:
        by_cat.setdefault(p["categorySlug"], []).append(p)

    active_categories = [
        cat for cat in site["allCategories"] if cat["slug"] in by_cat and len(by_cat[cat["slug"]]) > 0
    ]

    # Clean generated folders so removed products/categories don't leave stale files behind
    for folder in (ROOT / "products", ROOT / "category"):
        if folder.exists():
            shutil.rmtree(folder)

    # Homepage
    write_file(ROOT / "index.html", build_homepage(site, products, active_categories))

    # Active category pages only
    for cat in active_categories:
        write_file(
            ROOT / "category" / cat["slug"] / "index.html",
            build_category_page(site, cat, by_cat[cat["slug"]], active_categories),
        )

    # Individual product pages
    for p in products:
        write_file(
            ROOT / "products" / p["slug"] / "index.html",
            build_product_page(site, p, products, active_categories),
        )

    # Static trust pages
    write_file(ROOT / "about" / "index.html", build_about_page(site, active_categories))
    write_file(ROOT / "privacy" / "index.html", build_privacy_page(site, active_categories))
    write_file(ROOT / "contact" / "index.html", build_contact_page(site, active_categories))

    # 404, sitemap, robots
    write_file(ROOT / "404.html", build_404_page(site, active_categories))
    write_file(ROOT / "sitemap.xml", build_sitemap(site, products, active_categories))
    write_file(ROOT / "robots.txt", build_robots(site))

    total_pages = 1 + len(active_categories) + len(products) + 3 + 1
    print(
        f"Build complete: {len(products)} products, {len(active_categories)} active categories, "
        f"{total_pages} HTML pages + sitemap.xml + robots.txt"
    )


if __name__ == "__main__":
    main()
