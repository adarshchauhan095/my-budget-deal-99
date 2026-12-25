#!/usr/bin/env python3
"""Static e-commerce site generator for My Budget Deal 99.

Zero external dependencies. Reads data/products.json (single source of truth) and generates:
- index.html (storefront with live search, store filter, category chips, sort)
- category/<categorySlug>/index.html (active categories with store filter, search, sort)
- products/<slug>/index.html (SEO product pages without prices or fake ratings)
- about/index.html, privacy/index.html, contact/index.html, 404.html
- sitemap.xml, robots.txt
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
    '<defs><linearGradient id="mbd-logo-g" x1="0%" y1="0%" x2="100%" y2="100%">'
    '<stop offset="0%" stop-color="#1e293b"/><stop offset="100%" stop-color="#0f172a"/>'
    "</linearGradient></defs>"
    '<rect width="64" height="64" rx="14" fill="url(#mbd-logo-g)" stroke="#f59e0b" stroke-width="2"/>'
    '<path d="M17 22h30l-3.2 26H20.2L17 22z" fill="none" stroke="#f59e0b" stroke-width="4" stroke-linejoin="round"/>'
    '<path d="M24 22v-3a8 8 0 0 1 16 0v3" fill="none" stroke="#ffffff" stroke-width="4" stroke-linecap="round"/>'
    '<circle cx="32" cy="35.5" r="4.5" fill="#f59e0b"/>'
    "</svg>"
)

ICON_SEARCH = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" '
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

ICON_TAG = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
    'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M20.6 13.4 13.4 20.6a2 2 0 0 1-2.8 0L2 12V2h10l8.6 8.6a2 2 0 0 1 0 2.8Z"/>'
    '<circle cx="7.5" cy="7.5" r="1.5"/></svg>'
)

ICON_SHIELD = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
    'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10Z"/><path d="m9 12 2 2 4-4"/></svg>'
)

ICON_STORE = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
    'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M3 9l1.5-5h15L21 9"/><path d="M4 9v10a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9"/>'
    '<path d="M9 21v-6h6v6"/></svg>'
)

# Clean emoji-free category SVGs
ICON_FASHION = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
    'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M20.4 5.5 16 3l-4 3-4-3-4.4 2.5L2 9.5l3.5 1.8V21h13v-9.7L22 9.5l-1.6-4Z"/>'
    '<path d="M9 3a3 3 0 0 0 6 0"/></svg>'
)

ICON_FOOTWEAR = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
    'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M3 16.5V12l4-1 3 3h5l4 1.5c1.2.4 2 1.5 2 2.8V19H3v-2.5Z"/>'
    '<path d="M3 19h18M9 14l1.5-2M12.5 14l1.5-2"/></svg>'
)

ICON_WATCH = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
    'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<circle cx="12" cy="12" r="6"/><path d="M12 9v3l2 1.2"/>'
    '<path d="M9.5 6.3 10 2h4l.5 4.3M9.5 17.7 10 22h4l.5-4.3"/></svg>'
)

ICON_SUNGLASSES = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
    'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M3 10h18"/><path d="M4 10l1 5a3 3 0 0 0 6 0l1-5"/>'
    '<path d="M12 10l1 5a3 3 0 0 0 6 0l1-5"/><path d="M3 10 5 6h2M21 10l-2-4h-2"/></svg>'
)

ICON_BAG = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
    'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M6 8h12l1.2 12H4.8L6 8Z"/><path d="M9 8V6a3 3 0 0 1 6 0v2"/>'
    '<path d="M9.5 12h5"/></svg>'
)

ICON_BEAUTY = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
    'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M12 2.5s6 6.7 6 11a6 6 0 1 1-12 0c0-4.3 6-11 6-11Z"/>'
    '<path d="M9.5 14a2.5 2.5 0 0 0 2.5 2.5"/></svg>'
)

ICON_HOME_KITCHEN = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
    'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M3 10.5 12 3l9 7.5"/><path d="M5.5 9.5V20h13V9.5"/>'
    '<path d="M9.5 20v-6h5v6"/></svg>'
)

ICON_KITCHEN = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
    'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M7 9h10l-1 9a2 2 0 0 1-2 2h-4a2 2 0 0 1-2-2L7 9Z"/>'
    '<path d="M6 9h12"/><path d="M9 5h6l1 4H8l1-4Z"/><path d="M12 12v4"/></svg>'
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
    allowed = {"fashion", "footwear", "watches-sunglasses", "bags", "beauty", "home-kitchen"}
    return slug if slug in allowed else "fashion"


def product_icon(product: dict) -> str:
    sub = (product.get("subCategory") or "").lower()
    cat = (product.get("categorySlug") or "").lower()
    if "sunglass" in sub:
        return ICON_SUNGLASSES
    if "watch" in sub:
        return ICON_WATCH
    if "kitchen" in sub or "chopper" in product.get("name", "").lower():
        return ICON_KITCHEN
    if cat == "footwear":
        return ICON_FOOTWEAR
    if cat == "bags":
        return ICON_BAG
    if cat == "beauty":
        return ICON_BEAUTY
    if cat == "home-kitchen":
        return ICON_HOME_KITCHEN
    if cat == "watches-sunglasses":
        return ICON_WATCH
    return ICON_FASHION


def cat_icon(slug: str) -> str:
    mapping = {
        "fashion": ICON_FASHION,
        "footwear": ICON_FOOTWEAR,
        "watches-sunglasses": ICON_WATCH,
        "bags": ICON_BAG,
        "beauty": ICON_BEAUTY,
        "home-kitchen": ICON_HOME_KITCHEN,
    }
    return mapping.get(slug, ICON_TAG)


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
    base_url = site["baseUrl"].rstrip("/")
    canonical_url = base_url + canonical_path
    disclosure = e(site["disclosure"])
    site_name = e(site["name"])
    home_href = prefix if prefix else "./"
    socials = site["socials"]
    stores = site["stores"]

    store_links = "".join(
        f'<a href="{e(home_href)}?store={e(st["slug"])}" data-header-store="{e(st["slug"])}">{e(st["name"])}</a>'
        for st in stores
    )

    subnav_links = [
        f'<a href="{e(home_href)}"' + (' aria-current="page"' if active_nav == "home" else "") + ">All Deals</a>"
    ]
    for cat in active_categories:
        current = ' aria-current="page"' if active_nav == f"cat:{cat['slug']}" else ""
        subnav_links.append(f'<a href="{e(prefix)}category/{e(cat["slug"])}/"{current}>{e(cat["name"])}</a>')
    subnav_links.append('<span class="subnav-spacer" aria-hidden="true"></span>')
    for key, label in (("about", "About"), ("contact", "Contact")):
        current = ' aria-current="page"' if active_nav == key else ""
        subnav_links.append(f'<a href="{e(prefix)}{key}/"{current}>{label}</a>')

    footer_cat_links = "\n".join(
        f'<li><a href="{e(prefix)}category/{e(cat["slug"])}/">{e(cat["name"])}</a></li>'
        for cat in active_categories
    )
    footer_store_links = "\n".join(
        f'<li><a href="{e(home_href)}?store={e(st["slug"])}">{e(st["name"])} Deals</a></li>'
        for st in stores
    )

    return f"""<!DOCTYPE html>
<html lang="en">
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
  <meta property="og:locale" content="en_IN">
  <meta name="twitter:card" content="summary">
  <meta name="twitter:title" content="{e(title)}">
  <meta name="twitter:description" content="{e(description)}">
  <meta name="theme-color" content="#0f172a">
  <link rel="stylesheet" href="{e(prefix)}assets/styles.css">
  {extra_head}
</head>
<body>
  <a class="skip-link" href="#main-content">Skip to main content</a>
  <div class="disclosure-bar" role="note" aria-label="Affiliate disclosure">
    <div class="container">
      <p><span class="disclosure-tag">#ad</span>{disclosure}</p>
    </div>
  </div>
  <header class="site-header">
    <div class="container header-main">
      <a class="brand" href="{e(home_href)}">
        {ICON_LOGO}
        <span class="brand-text">
          <span class="brand-name">{site_name}</span>
          <span class="brand-sub">Curated Multi-Store Picks</span>
        </span>
      </a>
      <form id="header-search-form" class="header-search" role="search" data-home-url="{e(home_href)}">
        <label class="sr-only" for="product-search">Search products, brands, or stores</label>
        {ICON_SEARCH}
        <input id="product-search" class="header-search-input" type="search" placeholder="Search brands, products, categories, or stores..." autocomplete="off">
        <button id="search-clear" class="search-clear" type="button" aria-label="Clear search">&times;</button>
      </form>
      <button class="nav-toggle" type="button" aria-label="Toggle store links" aria-expanded="false" aria-controls="header-stores">
        {ICON_MENU}
      </button>
      <nav id="header-stores" class="header-stores" aria-label="Store links">
        <a href="{e(home_href)}" data-header-store="all">All</a>
        {store_links}
      </nav>
    </div>
    <nav class="subnav" aria-label="Categories">
      <div class="container subnav-inner">
        {"".join(subnav_links)}
      </div>
    </nav>
  </header>

  <main id="main-content">
    {body_html}
  </main>

  <footer class="site-footer">
    <div class="container">
      <div class="footer-grid">
        <div>
          <div class="footer-brand">{site_name}</div>
          <p class="footer-text">Curated fashion, footwear, watches, sunglasses, bags, beauty, and home essentials across Amazon, Flipkart, Ajio, and Myntra. No hardcoded prices or fake ratings.</p>
        </div>
        <div>
          <h3>Stores</h3>
          <ul class="footer-links">
            <li><a href="{e(home_href)}">All Stores</a></li>
            {footer_store_links}
          </ul>
        </div>
        <div>
          <h3>Categories</h3>
          <ul class="footer-links">
            {footer_cat_links}
          </ul>
        </div>
        <div>
          <h3>Company</h3>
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
        <p>&copy; {date.today().year} {site_name}. All product names, brands, and trademarks belong to their respective owners.</p>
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
    store_slug = product["storeSlug"]
    store_name = product["store"]
    vclass = cat_visual_class(cat_slug)
    detail_url = f"{prefix}products/{slug}/"
    cat_url = f"{prefix}category/{cat_slug}/"
    sub_tag = product.get("subCategory") or product["category"]
    search_blob = " ".join(
        [
            product["name"],
            product["brand"],
            product["category"],
            sub_tag,
            store_name,
            product.get("searchKeywords", ""),
        ]
    ).lower()

    return f"""<article class="product-card" data-product-card data-category="{e(cat_slug)}" data-store="{e(store_slug)}" data-name="{e(product['name'].lower())}" data-brand="{e(product['brand'].lower())}" data-search="{e(search_blob)}">
  <a class="card-visual card-visual--{vclass}" href="{e(detail_url)}" aria-label="View details for {e(product['name'])}">
    <span class="card-visual-top">
      <span class="store-badge store-badge--{e(store_slug)}">{e(store_name)}</span>
      <span class="subcat-tag">{e(sub_tag)}</span>
    </span>
    <span class="card-icon">{product_icon(product)}</span>
    <span class="card-brand-watermark">{e(product['brand'])}</span>
  </a>
  <div class="card-body">
    <div class="card-meta-row">
      <span class="card-brand">{e(product['brand'])}</span>
      <a class="cat-badge" href="{e(cat_url)}">{e(product['category'])}</a>
    </div>
    <h3 class="card-title"><a href="{e(detail_url)}">{e(product['name'])}</a></h3>
    <p class="card-price-note">{ICON_TAG}<span>Check price on {e(store_name)}</span></p>
    <div class="card-actions">
      <a class="btn btn-primary" href="{e(product['affiliateUrl'])}" target="_blank" rel="nofollow sponsored noopener">
        <span>View Deal</span>{ICON_EXTERNAL}
      </a>
      <a class="btn btn-secondary" href="{e(detail_url)}">Details</a>
    </div>
    <p class="card-ad-line">#ad &middot; Affiliate link</p>
  </div>
</article>"""


def build_homepage(site: dict, products: list[dict], active_categories: list[dict]) -> str:
    base_url = site["baseUrl"].rstrip("/")
    cat_counts: dict[str, int] = {}
    store_counts: dict[str, int] = {}
    for p in products:
        cat_counts[p["categorySlug"]] = cat_counts.get(p["categorySlug"], 0) + 1
        store_counts[p["storeSlug"]] = store_counts.get(p["storeSlug"], 0) + 1

    cat_tiles_html = "\n".join(
        f"""<a class="cat-tile" href="category/{e(cat['slug'])}/">
  <span class="cat-tile-ico card-visual--{cat_visual_class(cat['slug'])}">{cat_icon(cat['slug'])}</span>
  <strong>{e(cat['name'])}</strong>
  <span>{cat_counts[cat['slug']]} {("item" if cat_counts[cat['slug']] == 1 else "items")}</span>
</a>"""
        for cat in active_categories
    )

    store_chips = [
        f'<button type="button" class="store-chip active" aria-pressed="true" data-filter-store="all"><span class="store-dot store-dot--all"></span>All <span class="chip-count">({len(products)})</span></button>'
    ]
    for st in site["stores"]:
        cnt = store_counts.get(st["slug"], 0)
        store_chips.append(
            f'<button type="button" class="store-chip" aria-pressed="false" data-filter-store="{e(st["slug"])}">'
            f'<span class="store-dot store-dot--{e(st["slug"])}"></span>{e(st["name"])} <span class="chip-count">({cnt})</span></button>'
        )

    cat_chips = [
        f'<button type="button" class="chip active" aria-pressed="true" data-filter-category="all">All Categories <span class="chip-count">({len(products)})</span></button>'
    ]
    for cat in active_categories:
        cnt = cat_counts.get(cat["slug"], 0)
        cat_chips.append(
            f'<button type="button" class="chip" aria-pressed="false" data-filter-category="{e(cat["slug"])}">{e(cat["name"])} <span class="chip-count">({cnt})</span></button>'
        )

    hero_store_pills = "".join(
        f'<a class="hero-store-pill" href="?store={e(st["slug"])}">{e(st["name"])} &middot; {store_counts.get(st["slug"], 0)}</a>'
        for st in site["stores"]
    )

    cards_html = "\n".join(render_product_card(p, "") for p in products)

    website_ld = {
        "@context": "https://schema.org",
        "@type": "WebSite",
        "name": site["name"],
        "url": base_url + "/",
        "description": "Curated shopping picks across Amazon, Flipkart, Ajio, and Myntra with live prices checked directly on each retailer.",
    }
    item_list_ld = {
        "@context": "https://schema.org",
        "@type": "ItemList",
        "name": f"{site['name']} Curated Deals",
        "numberOfItems": len(products),
        "itemListElement": [
            {
                "@type": "ListItem",
                "position": idx,
                "name": p["name"],
                "url": f"{base_url}/products/{p['slug']}/",
            }
            for idx, p in enumerate(products, start=1)
        ],
    }
    verification_token = site.get("googleSiteVerification", "").strip()
    verification_meta = (
        f'<meta name="google-site-verification" content="{e(verification_token)}" />\n  '
        if verification_token
        else ""
    )
    extra_head = verification_meta + json_ld_script(website_ld) + "\n  " + json_ld_script(item_list_ld)

    body = f"""<section class="hero">
  <div class="container hero-grid">
    <div>
      <span class="hero-eyebrow">Multi-Store Curated Deals</span>
      <h1>Discover Everyday Essentials Across Top Indian Stores</h1>
      <p class="hero-lead">Browse {len(products)} handpicked products across fashion, footwear, watches, sunglasses, bags, beauty, and home &amp; kitchen. Every link goes straight to the official retailer so you always see the live price, size, and availability.</p>
      <div class="hero-actions">
        <a class="btn btn-primary btn-lg" href="#catalog">Browse All {len(products)} Picks</a>
        <a class="btn btn-outline-light btn-lg" href="category/fashion/">Explore Fashion</a>
      </div>
    </div>
    <div class="hero-panel" aria-label="Catalog summary">
      <div class="hero-stats">
        <div class="hero-stat">
          <strong>{len(products)}</strong>
          <span>Products</span>
        </div>
        <div class="hero-stat">
          <strong>{len(site['stores'])}</strong>
          <span>Stores</span>
        </div>
        <div class="hero-stat">
          <strong>{len(active_categories)}</strong>
          <span>Categories</span>
        </div>
      </div>
      <div class="hero-store-pills">
        {hero_store_pills}
      </div>
    </div>
  </div>
</section>

<section id="catalog" class="catalog-section">
  <div class="container">
    <div class="cat-tiles" aria-label="Shop by category">
      {cat_tiles_html}
    </div>

    <div class="filter-panel" aria-label="Filter deals">
      <div class="filter-row">
        <div class="filter-group" role="group" aria-label="Store filter">
          <span class="filter-label">Store</span>
          {"".join(store_chips)}
        </div>
      </div>
      <div class="filter-row">
        <div class="filter-group" role="group" aria-label="Category filter">
          <span class="filter-label">Category</span>
          {"".join(cat_chips)}
        </div>
      </div>
    </div>

    <div class="catalog-head">
      <div class="catalog-head-left">
        <h2>All Curated Deals</h2>
        <p id="result-count" class="result-count">Showing {len(products)} of {len(products)} products</p>
      </div>
      <div class="sort-wrap">
        <label for="sort-select">Sort by</label>
        <select id="sort-select" class="sort-select">
          <option value="featured">Featured</option>
          <option value="name-asc">Name: A to Z</option>
          <option value="name-desc">Name: Z to A</option>
          <option value="store">Store</option>
          <option value="brand">Brand: A to Z</option>
        </select>
      </div>
    </div>

    <div id="product-grid" class="product-grid">
      {cards_html}
    </div>

    <div id="empty-state" class="empty-state" hidden>
      <h3 id="empty-title">No matching products found</h3>
      <p id="empty-text">Try clearing your search or resetting filters.</p>
      <button id="reset-filters" type="button" class="btn btn-dark">Reset All Filters</button>
    </div>

    <div class="trust-grid" aria-label="Our editorial policy">
      <div class="trust-card">
        <span class="trust-ico">{ICON_TAG}</span>
        <div>
          <h3>No Hardcoded Prices</h3>
          <p>Prices and offers change constantly across stores, so we always direct you to check the live price on the retailer page.</p>
        </div>
      </div>
      <div class="trust-card">
        <span class="trust-ico">{ICON_SHIELD}</span>
        <div>
          <h3>No Fake Ratings or Reviews</h3>
          <p>We never publish made-up star ratings, discount claims, or fake testimonials. Read verified buyer reviews directly on each store.</p>
        </div>
      </div>
      <div class="trust-card">
        <span class="trust-ico">{ICON_STORE}</span>
        <div>
          <h3>Direct Affiliate Links</h3>
          <p>Every View Deal button opens an official affiliate link for Amazon, Flipkart, Ajio, or Myntra at no extra cost to you.</p>
        </div>
      </div>
    </div>
  </div>
</section>"""

    return render_shell(
        site=site,
        active_categories=active_categories,
        title="My Budget Deal 99 – Curated Deals Across Amazon, Flipkart, Ajio & Myntra",
        description=f"Browse {len(products)} curated picks across fashion, footwear, watches, sunglasses, bags, beauty, and home & kitchen from Amazon, Flipkart, Ajio, and Myntra. Check live prices directly on each store.",
        canonical_path="/",
        prefix="",
        body_html=body,
        active_nav="home",
        extra_head=extra_head,
    )


def build_category_page(
    site: dict,
    category: dict,
    cat_products: list[dict],
    active_categories: list[dict],
) -> str:
    prefix = "../../"
    base_url = site["baseUrl"].rstrip("/")
    canonical_path = f"/category/{category['slug']}/"

    store_counts: dict[str, int] = {}
    for p in cat_products:
        store_counts[p["storeSlug"]] = store_counts.get(p["storeSlug"], 0) + 1

    store_chips = [
        f'<button type="button" class="store-chip active" aria-pressed="true" data-filter-store="all"><span class="store-dot store-dot--all"></span>All <span class="chip-count">({len(cat_products)})</span></button>'
    ]
    for st in site["stores"]:
        cnt = store_counts.get(st["slug"], 0)
        if cnt > 0:
            store_chips.append(
                f'<button type="button" class="store-chip" aria-pressed="false" data-filter-store="{e(st["slug"])}">'
                f'<span class="store-dot store-dot--{e(st["slug"])}"></span>{e(st["name"])} <span class="chip-count">({cnt})</span></button>'
            )

    cards_html = "\n".join(render_product_card(p, prefix) for p in cat_products)

    collection_ld = {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "name": f"{category['name']} – {site['name']}",
        "description": category["description"],
        "url": base_url + canonical_path,
    }
    item_list_ld = {
        "@context": "https://schema.org",
        "@type": "ItemList",
        "name": f"{category['name']} Products",
        "numberOfItems": len(cat_products),
        "itemListElement": [
            {
                "@type": "ListItem",
                "position": idx,
                "name": p["name"],
                "url": f"{base_url}/products/{p['slug']}/",
            }
            for idx, p in enumerate(cat_products, start=1)
        ],
    }
    breadcrumb_ld = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": site["name"], "item": base_url + "/"},
            {"@type": "ListItem", "position": 2, "name": category["name"], "item": base_url + canonical_path},
        ],
    }
    extra_head = json_ld_script(collection_ld) + "\n  " + json_ld_script(item_list_ld) + "\n  " + json_ld_script(breadcrumb_ld)

    body = f"""<section class="page-hero">
  <div class="container">
    <nav class="breadcrumbs" aria-label="Breadcrumb">
      <a href="../../">All Deals</a>
      <span aria-hidden="true">/</span>
      <span>{e(category['name'])}</span>
    </nav>
    <h1>{e(category['name'])}</h1>
    <p>{e(category['description'])}</p>
  </div>
</section>

<section class="catalog-section">
  <div class="container">
    <div class="filter-panel">
      <div class="filter-row">
        <div class="filter-group" role="group" aria-label="Store filter">
          <span class="filter-label">Store</span>
          {"".join(store_chips)}
        </div>
        <div class="sort-wrap">
          <label for="sort-select">Sort by</label>
          <select id="sort-select" class="sort-select">
            <option value="featured">Featured</option>
            <option value="name-asc">Name: A to Z</option>
            <option value="name-desc">Name: Z to A</option>
            <option value="store">Store</option>
            <option value="brand">Brand: A to Z</option>
          </select>
        </div>
      </div>
    </div>

    <div class="catalog-head">
      <div class="catalog-head-left">
        <h2>{e(category['name'])} Picks</h2>
        <p id="result-count" class="result-count">Showing {len(cat_products)} of {len(cat_products)} products</p>
      </div>
    </div>

    <div id="product-grid" class="product-grid">
      {cards_html}
    </div>

    <div id="empty-state" class="empty-state" hidden>
      <h3 id="empty-title">No matching products found</h3>
      <p id="empty-text">Try resetting filters to browse all items in this category.</p>
      <button id="reset-filters" type="button" class="btn btn-dark">Reset Filters</button>
    </div>
  </div>
</section>"""

    return render_shell(
        site=site,
        active_categories=active_categories,
        title=f"{category['name']} Deals – {site['name']}",
        description=f"Browse {len(cat_products)} {category['name'].lower()} picks from top Indian stores. Check live prices, sizes, and buyer reviews directly on each retailer.",
        canonical_path=canonical_path,
        prefix=prefix,
        body_html=body,
        active_nav=f"cat:{category['slug']}",
        extra_head=extra_head,
    )


def build_product_page(
    site: dict,
    product: dict,
    all_products: list[dict],
    active_categories: list[dict],
) -> str:
    prefix = "../../"
    base_url = site["baseUrl"].rstrip("/")
    slug = product["slug"]
    cat_slug = product["categorySlug"]
    store_slug = product["storeSlug"]
    store_name = product["store"]
    vclass = cat_visual_class(cat_slug)
    canonical_path = f"/products/{slug}/"
    product_url = base_url + canonical_path

    # Product schema intentionally excludes offers/price and aggregateRating
    product_ld = {
        "@context": "https://schema.org",
        "@type": "Product",
        "name": product["name"],
        "description": product["seoDescription"],
        "category": product["category"],
        "brand": {"@type": "Brand", "name": product["brand"]},
        "url": product_url,
    }
    breadcrumb_ld = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": site["name"], "item": base_url + "/"},
            {"@type": "ListItem", "position": 2, "name": product["category"], "item": f"{base_url}/category/{cat_slug}/"},
            {"@type": "ListItem", "position": 3, "name": product["shortName"], "item": product_url},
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

    same_cat = [p for p in all_products if p["categorySlug"] == cat_slug and p["slug"] != slug]
    other_cat = [p for p in all_products if p["categorySlug"] != cat_slug]
    related = (same_cat + other_cat)[:4]
    related_cards = "\n".join(render_product_card(p, prefix) for p in related)

    body = f"""<section class="section">
  <div class="container">
    <nav class="breadcrumbs breadcrumbs--light" aria-label="Breadcrumb">
      <a href="../../">All Deals</a>
      <span aria-hidden="true">/</span>
      <a href="../../category/{e(cat_slug)}/">{e(product['category'])}</a>
      <span aria-hidden="true">/</span>
      <span>{e(product['shortName'])}</span>
    </nav>

    <article class="product-hero">
      <div class="card-visual product-hero-visual card-visual--{vclass}">
        <span class="card-visual-top">
          <span class="store-badge store-badge--{e(store_slug)}">{e(store_name)}</span>
          <span class="subcat-tag">{e(product.get('subCategory', product['category']))}</span>
        </span>
        <span class="card-icon">{product_icon(product)}</span>
        <span class="card-brand-watermark">{e(product['brand'])}</span>
      </div>
      <div>
        <div class="product-meta-row">
          <span class="store-badge store-badge--{e(store_slug)}">{e(store_name)}</span>
          <a class="cat-badge" href="../../category/{e(cat_slug)}/">{e(product['category'])}</a>
          <span class="cat-badge">Brand: {e(product['brand'])}</span>
        </div>
        <h1>{e(product['name'])}</h1>
        <p class="product-intro">{e(product['intro'])}</p>
        <div class="disclosure-inline" role="note">
          <strong>#ad</strong> &mdash; {e(site['disclosure'])}
        </div>
        <div class="cta-row">
          <a class="btn btn-primary btn-lg" href="{e(product['affiliateUrl'])}" target="_blank" rel="nofollow sponsored noopener">
            <span>View Deal on {e(store_name)}</span>{ICON_EXTERNAL}
          </a>
          <p class="detail-note">Check price on {e(store_name)}, along with size, availability, and buyer reviews.</p>
        </div>
      </div>
    </article>

    <div class="detail-grid">
      <section class="content-card">
        <h2>Key Highlights</h2>
        <ul class="clean-list">
          {benefits_html}
        </ul>
      </section>
      <section class="content-card">
        <h2>Best Suited For</h2>
        <ul class="clean-list">
          {best_for_html}
        </ul>
      </section>
      <section class="content-card">
        <h2>Usage &amp; Care Tips</h2>
        <ol class="clean-list">
          {how_to_html}
        </ol>
      </section>
      <section class="content-card">
        <h2>What to Check on {e(store_name)} Before Buying</h2>
        <ul class="clean-list">
          {check_html}
        </ul>
      </section>
    </div>

    <section class="faq-section" aria-labelledby="faq-heading">
      <h2 id="faq-heading">Frequently Asked Questions</h2>
      {faqs_html}
    </section>

    <section class="bottom-cta">
      <h2>Check Live Price &amp; Availability</h2>
      <p>View current pricing, delivery estimates, size charts, and verified customer reviews for {e(product['name'])} directly on {e(store_name)}.</p>
      <a class="btn btn-primary btn-lg" href="{e(product['affiliateUrl'])}" target="_blank" rel="nofollow sponsored noopener">
        <span>View Deal on {e(store_name)}</span>{ICON_EXTERNAL}
      </a>
      <p class="ad-note">#ad &mdash; {e(site['disclosure'])}</p>
    </section>

    <section aria-labelledby="related-heading">
      <div class="section-head">
        <h2 id="related-heading">You May Also Like</h2>
      </div>
      <div class="product-grid">
        {related_cards}
      </div>
    </section>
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


def build_about_page(site: dict, products: list[dict], active_categories: list[dict]) -> str:
    prefix = "../"
    body = f"""<section class="page-hero">
  <div class="container">
    <nav class="breadcrumbs" aria-label="Breadcrumb">
      <a href="../">All Deals</a>
      <span aria-hidden="true">/</span>
      <span>About</span>
    </nav>
    <h1>About {e(site['name'])}</h1>
    <p>A clean, straightforward shopping guide featuring curated picks from Amazon, Flipkart, Ajio, and Myntra.</p>
  </div>
</section>

<section class="section">
  <div class="container">
    <div class="prose-card">
      <h2>What We Do</h2>
      <p><strong>{e(site['name'])}</strong> brings together {len(products)} practical everyday products across fashion, footwear, watches, sunglasses, bags, beauty, and home &amp; kitchen. Each listing links directly to the official retailer so you can inspect current pricing, variants, and verified buyer feedback in one place.</p>

      <h2>Our Transparency Standards</h2>
      <ul>
        <li><strong>No hardcoded prices:</strong> Online prices and promotions change frequently across retailers. We never list fixed or outdated prices — always check the live price on the store page.</li>
        <li><strong>No fake ratings or discounts:</strong> We do not publish invented star ratings, review counts, or discount percentages.</li>
        <li><strong>No hotlinked product images:</strong> Clean category placeholder artwork keeps pages fast and respects retailer image policies.</li>
        <li><strong>Honest category pages:</strong> Category pages are generated strictly from active products listed in our catalog.</li>
      </ul>

      <h2>Affiliate Disclosure</h2>
      <p>{e(site['disclosure'])}</p>
      <p>Clicking a deal link and completing a qualifying purchase may earn us a small commission from the retailer or affiliate network at zero additional cost to you.</p>
    </div>
  </div>
</section>"""

    return render_shell(
        site=site,
        active_categories=active_categories,
        title=f"About – {site['name']}",
        description=f"Learn how {site['name']} curates affiliate shopping picks across Amazon, Flipkart, Ajio, and Myntra with full disclosure and no fake prices or ratings.",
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
      <h2>Static Website</h2>
      <p><strong>{e(site['name'])}</strong> is a static HTML, CSS, and JavaScript website hosted on GitHub Pages. There are no user accounts, login forms, payment checkouts, or backend databases storing personal information.</p>

      <h2>Cookies &amp; Local Filtering</h2>
      <p>We do not run third-party advertising cookies or analytics trackers on this site. Search, category filters, store filters, and sorting all execute locally inside your browser — your search queries are never transmitted to any server.</p>

      <h2>Affiliate &amp; External Links</h2>
      <p>Product buttons link to external retailers (Amazon, Flipkart, Ajio, and Myntra) and affiliate link shorteners. {e(site['disclosure'])}</p>
      <p>Once you click through to an external retailer or social media platform (Instagram, YouTube, or Telegram), that platform&rsquo;s own privacy policy and cookie practices apply.</p>

      <h2>Hosting Logs</h2>
      <p>Because this site is hosted on GitHub Pages, standard technical request logs (such as IP address and browser user agent) may be processed by GitHub in accordance with GitHub&rsquo;s privacy statement.</p>

      <h2>Questions</h2>
      <p>For questions about this policy, reach out through the official social channels listed on our <a href="../contact/">Contact page</a>.</p>
    </div>
  </div>
</section>"""

    return render_shell(
        site=site,
        active_categories=active_categories,
        title=f"Privacy Policy – {site['name']}",
        description=f"Privacy Policy for {site['name']} — static storefront with local browser filtering, no personal data collection, and clear affiliate disclosures.",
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
    <p>Reach out for broken link reports, product suggestions, or daily shopping updates through our official social channels.</p>
  </div>
</section>

<section class="section">
  <div class="container">
    <div class="prose-card">
      <h2>Official Channels</h2>
      <p>This static website does not include a backend contact form. You can connect with us directly on any of these official profiles:</p>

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

      <h2>Orders, Returns &amp; Warranty Support</h2>
      <p>{e(site['name'])} is not a direct seller. For order tracking, returns, refunds, delivery issues, or warranty claims, please contact customer support directly inside the store where you placed your order (Amazon, Flipkart, Ajio, or Myntra).</p>
    </div>
  </div>
</section>"""

    return render_shell(
        site=site,
        active_categories=active_categories,
        title=f"Contact – {site['name']}",
        description=f"Connect with {site['name']} on Instagram, YouTube, and Telegram for deal updates or link inquiries.",
        canonical_path="/contact/",
        prefix=prefix,
        body_html=body,
        active_nav="contact",
    )


def build_404_page(site: dict, active_categories: list[dict]) -> str:
    prefix = f"{SITE_SUBPATH}/"
    cat_buttons = "\n".join(
        f'<a class="btn btn-secondary" href="{e(prefix)}category/{e(cat["slug"])}/">{e(cat["name"])}</a>'
        for cat in active_categories
    )
    body = f"""<section class="section">
  <div class="container">
    <div class="error-wrap">
      <div class="error-code">404</div>
      <h1>Page Not Found</h1>
      <p>The page you are looking for may have moved or the URL might be misspelled. Return to the storefront or explore a category below.</p>
      <div class="error-actions">
        <a class="btn btn-primary" href="{e(prefix)}">Back to All Deals</a>
        {cat_buttons}
      </div>
    </div>
  </div>
</section>"""

    return render_shell(
        site=site,
        active_categories=active_categories,
        title=f"Page Not Found (404) – {site['name']}",
        description="The requested page could not be found on My Budget Deal 99.",
        canonical_path="/404.html",
        prefix=prefix,
        body_html=body,
        robots="noindex, follow",
    )


def build_sitemap(site: dict, products: list[dict], active_categories: list[dict]) -> str:
    base = site["baseUrl"].rstrip("/")
    today = date.today().isoformat()
    urls = [(f"{base}/", today, "1.0")]
    for cat in active_categories:
        urls.append((f"{base}/category/{cat['slug']}/", today, "0.85"))
    for p in products:
        urls.append((f"{base}/products/{p['slug']}/", p.get("dateAdded", today), "0.8"))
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

    # Validate uniqueness & required fields
    seen_slugs: set[str] = set()
    for p in products:
        slug = p["slug"]
        if slug in seen_slugs:
            raise ValueError(f"Duplicate product slug: {slug}")
        seen_slugs.add(slug)
        if not p["affiliateUrl"].startswith(("https://", "http://")):
            raise ValueError(f"Invalid affiliateUrl for {slug}")

    by_cat: dict[str, list[dict]] = {}
    for p in products:
        by_cat.setdefault(p["categorySlug"], []).append(p)

    active_categories = [
        cat for cat in site["allCategories"] if by_cat.get(cat["slug"])
    ]

    for folder in (ROOT / "products", ROOT / "category"):
        if folder.exists():
            shutil.rmtree(folder)

    write_file(ROOT / "index.html", build_homepage(site, products, active_categories))

    for cat in active_categories:
        write_file(
            ROOT / "category" / cat["slug"] / "index.html",
            build_category_page(site, cat, by_cat[cat["slug"]], active_categories),
        )

    for p in products:
        write_file(
            ROOT / "products" / p["slug"] / "index.html",
            build_product_page(site, p, products, active_categories),
        )

    write_file(ROOT / "about" / "index.html", build_about_page(site, products, active_categories))
    write_file(ROOT / "privacy" / "index.html", build_privacy_page(site, active_categories))
    write_file(ROOT / "contact" / "index.html", build_contact_page(site, active_categories))
    write_file(ROOT / "404.html", build_404_page(site, active_categories))
    write_file(ROOT / "sitemap.xml", build_sitemap(site, products, active_categories))
    write_file(ROOT / "robots.txt", build_robots(site))

    total_pages = 1 + len(active_categories) + len(products) + 3 + 1
    print(
        f"Build complete: {len(products)} products, {len(active_categories)} categories, "
        f"{total_pages} HTML pages + sitemap.xml + robots.txt"
    )


if __name__ == "__main__":
    main()
