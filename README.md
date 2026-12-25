# My Budget Deal 99

Static HTML/CSS/JS Amazon affiliate deals website (`https://adarshchauhan095.github.io/my-budget-deal-99`).

- **Zero libraries / zero paid APIs** — pure HTML, CSS, aur vanilla JS (fast mobile loading).
- **Single source of truth:** saare products [`data/products.json`](data/products.json) me rakhe hain.
- **No fake data:** koi price, koi fake rating/review, ya khaali category ka "jald aa raha hai" page nahi.

## Folder Structure

```text
my-budget-deal-99/
├── index.html                  # Homepage (search + category filter chips + product cards)
├── 404.html                    # GitHub Pages 404 page
├── sitemap.xml                 # Google Search Console ke liye sitemap
├── robots.txt                  # Crawler instructions + sitemap URL
├── .nojekyll                   # GitHub Pages static serving flag
├── data/
│   └── products.json           # Saare products aur site config yahan hai
├── scripts/
│   └── build.py                # Zero-dependency Python generator
├── assets/
│   ├── styles.css              # Pure responsive CSS
│   ├── app.js                  # Search, category chips aur mobile nav JS
│   └── favicon.svg             # Inline brand icon
├── products/<slug>/index.html  # Har product ka apna SEO page
├── category/<slug>/index.html  # Sirf active (non-empty) categories ke pages
├── about/index.html
├── privacy/index.html
└── contact/index.html
```

## Naya Product Kaise Jodein (Step-by-Step)

Baad me 50+ products jodna bahut aasan hai:

1. **`data/products.json` kholo.**
2. `"products": [ ... ]` list me ek naya object jodo:

```json
{
  "slug": "unique-url-slug",
  "name": "Exact Product Name",
  "shortName": "Short Breadcrumb Name",
  "brand": "Brand Name",
  "category": "Kitchen",
  "categorySlug": "kitchen",
  "affiliateUrl": "https://link.amazon/YOUR_CODE",
  "shortBenefit": "2 line ka clear Hindi+English fayda.",
  "cardTag": "Key Spec Tag",
  "searchKeywords": "hinglish search terms user google ya box me likhte hain",
  "seoTitle": "Product Name | Kitchen Deal – My Budget Deal 99",
  "seoDescription": "Short honest meta description bina price ke.",
  "intro": "Product page ke upar wala chhota intro.",
  "benefits": ["Fayda 1", "Fayda 2", "Fayda 3"],
  "bestFor": ["Kiske liye sahi hai 1", "Kiske liye sahi hai 2"],
  "howToUse": ["Step 1", "Step 2", "Step 3"],
  "checkBeforeBuying": ["Amazon par kya check karein 1", "Price aur warranty check karein"],
  "faqs": [
    { "q": "Sawal 1?", "a": "Seedha jawab." },
    { "q": "Sawal 2?", "a": "Seedha jawab." },
    { "q": "Sawal 3?", "a": "Seedha jawab." }
  ],
  "dateAdded": "2026-12-25"
}
```

   - Allowed `categorySlug` values (ya `"allCategories"` me nayi category add karein):
     `kitchen`, `home`, `beauty`, `personal-care`, `fashion`, `toys`.
   - Jaise hi kisi category me pehla product judega (jaise `beauty`), uska `/category/beauty/` page aur nav/footer link **automatically** ban jayega.

3. **Rules yaad rakhein:**
   - **Price kabhi mat likho** (Amazon Associates rule — price badalta rehta hai).
   - **Fake rating/review mat daalo.**
   - Sirf official Amazon affiliate link use karo (`build.py` apne aap `rel="nofollow sponsored noopener"` aur `#ad` disclosure lagata hai).

4. **Site rebuild karo:**

```bash
python3 scripts/build.py
```

Ye command `index.html`, saare product pages, active category pages, `about/`, `privacy/`, `contact/`, `404.html`, `sitemap.xml`, aur `robots.txt` ko automatically update kar degi.

## Local Preview Kaise Karein

```bash
python3 -m http.server 8000
```

Phir browser me `http://127.0.0.1:8000/` kholo.

## GitHub Pages Par Live Kaise Karein

```bash
git init
git add .
git commit -m "Initial My Budget Deal 99 static affiliate site"
git branch -M main
git remote add origin https://github.com/adarshchauhan095/my-budget-deal-99.git
git push -u origin main
```

Push ke baad:
1. GitHub repo → **Settings → Pages → Source: Deploy from a branch (`main`, `/ (root)`)**.
2. Live URL verify karo: `https://adarshchauhan095.github.io/my-budget-deal-99/`
3. **Google Search Console** me site verify karke `sitemap.xml` submit karo (`https://adarshchauhan095.github.io/my-budget-deal-99/sitemap.xml`).
