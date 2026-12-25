# My Budget Deal 99

Static English e-commerce affiliate storefront (`https://adarshchauhan095.github.io/my-budget-deal-99/`) covering curated picks across **Amazon**, **Flipkart**, **Ajio**, and **Myntra**.

- **Zero dependencies & zero paid APIs** — pure HTML, CSS, and vanilla JavaScript.
- **Single source of truth:** all products, categories, and store metadata live in [`data/products.json`](data/products.json).
- **Strict compliance:** no hardcoded prices, no fake ratings or discounts, no hotlinked retailer images, and clear `#ad` disclosure on every page.
- **SEO ready:** unique titles & meta descriptions, Open Graph tags, canonical URLs, JSON-LD (`WebSite`, `ItemList`, `CollectionPage`, `Product` without offers/ratings, `BreadcrumbList`), `sitemap.xml`, and `robots.txt`.

## Folder Structure

```text
my-budget-deal-99/
├── index.html                  # Homepage (search, store filter, category chips, sort, 53 products)
├── 404.html                    # GitHub Pages 404 page
├── sitemap.xml                 # Generated XML sitemap for search engines
├── robots.txt                  # Crawler instructions + sitemap URL
├── .nojekyll                   # GitHub Pages static serving flag
├── data/
│   └── products.json           # Single source of truth for site config & products
├── scripts/
│   └── build.py                # Zero-dependency Python static site generator
├── assets/
│   ├── styles.css              # Responsive storefront stylesheet
│   ├── app.js                  # Live search, store/category filters, sorting, URL params
│   └── favicon.svg             # Inline brand icon
├── category/<slug>/index.html  # Auto-generated pages for non-empty categories
├── products/<slug>/index.html  # Individual SEO page for every product
├── about/index.html
├── privacy/index.html
└── contact/index.html
```

## How to Add a New Product

1. Open `data/products.json`.
2. Append a new product object to `"products": [ ... ]` with:
   - `slug` (unique URL slug)
   - `name`, `shortName`, `brand`
   - `store` (`Amazon` | `Flipkart` | `Ajio` | `Myntra`) and `storeSlug` (`amazon` | `flipkart` | `ajio` | `myntra`)
   - `category`, `categorySlug`, `subCategory`
   - `affiliateUrl` (exact official affiliate URL)
   - `searchKeywords`, `seoTitle`, `seoDescription`, `intro`
   - `benefits`, `bestFor`, `howToUse`, `checkBeforeBuying`, `faqs`
   - `dateAdded` (`YYYY-MM-DD`)
3. Never include prices, ratings, or discount claims.
4. Rebuild the static site:

```bash
python3 scripts/build.py
```

## Local Preview

```bash
python3 -m http.server 8000
```

Open `http://127.0.0.1:8000/` in your browser.
