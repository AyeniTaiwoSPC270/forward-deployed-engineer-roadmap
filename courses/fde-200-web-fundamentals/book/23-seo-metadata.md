# Metadata: how the page is described to machines

> Search engines, chat apps, and screen readers all read your metadata. It is a small amount of markup that decides what your link looks like everywhere it is shared.

## The head, minimally

```html
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Order tracking — Acme</title>
  <meta name="description" content="Track your order in real time, from warehouse to door.">
  <link rel="canonical" href="https://acme.example/orders/8821">
</head>
```

**`charset` first**, within the first 1024 bytes, or the browser re-parses the document and may show mojibake briefly.

**`viewport`** is what makes a page usable on a phone. Without it, mobile browsers render at 980 px and zoom out.

**`title`** is the strongest on-page signal and the text in the browser tab and search result. Unique per page, under ~60 characters, most specific term first.

**`description`** does not directly rank, but it is the snippet, and a good one earns clicks. Unique per page, ~150 characters.

**`canonical`** names the preferred URL, so `?utm_source=...` variants do not compete with each other.

## Open Graph and social cards

```html
<meta property="og:type" content="website">
<meta property="og:title" content="Order tracking — Acme">
<meta property="og:description" content="Track your order in real time.">
<meta property="og:image" content="https://acme.example/og/order-8821.png">
<meta property="og:url" content="https://acme.example/orders/8821">
<meta name="twitter:card" content="summary_large_image">
```

The image is the part people get wrong: **1200×630**, absolute URL, no transparency, readable at thumbnail size. A link preview with a broken image is worse than none.

Test with a preview debugger for the platform, or at least open the image URL directly.

## Structured data

JSON-LD tells search engines what the page is about, machine-readably.

```html
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "Product",
  "name": "Steel shelving unit",
  "sku": "SH-4410",
  "offers": { "@type": "Offer", "price": "189.00", "priceCurrency": "GBP", "availability": "https://schema.org/InStock" }
}
</script>
```

Use it for products, articles, events, recipes, FAQs, and organisations. Validate with a structured data testing tool, and keep it consistent with the visible page — mismatches are a spam signal.

## Headings and structure

One `<h1>` matching the page's purpose, then `<h2>` for sections. Heading levels describe structure, not font size; use CSS for size.

```html
<main>
  <h1>Order 8821</h1>
  <section><h2>Delivery</h2>...</section>
  <section><h2>Items</h2>...</section>
</main>
```

Links should have descriptive text. "Click here" tells a search engine and a screen reader nothing.

```html
<a href="/returns">Read the returns policy</a>
```

## Crawlability

- **`robots.txt`** at the root: what may be crawled.
- **`sitemap.xml`**: the URLs you want indexed, with last-modified dates.
- **`robots` meta**: `<meta name="robots" content="noindex">` for pages that must not appear (staging, search results, thin content).

```txt
User-agent: *
Disallow: /admin/
Disallow: /search?
Sitemap: https://acme.example/sitemap.xml
```

A `noindex` on staging is essential; a staging site in the index is a common and embarrassing finding.

## Client-rendered pages and SEO

Search engines execute JavaScript, but not perfectly and not instantly. Content that requires a click, a scroll, or a slow API call may never be indexed.

The reliable approach: **server-render or statically generate the content that matters** — the title, the description, the main text, the links. Interactivity can hydrate afterwards.

```html
<!-- what the crawler should see in the initial HTML -->
<h1>Order 8821 — delivered 3 December</h1>
<p>Two items, delivered to Manchester.</p>
```

Also: **each route needs its own title and description**, set on the server or via a framework's head API. A single-page app with one `<title>` is one page to a search engine.

## URLs

- **Readable**: `/orders/8821/tracking` beats `/o?id=8821&v=trk`.
- **Stable**: changing URLs loses rankings; redirect permanently if you must.
- **Lowercase, hyphenated**, no IDs where a slug fits.
- **No tracking parameters** in canonical URLs.

## Performance is SEO

Core Web Vitals are a ranking input, and a slow page loses users before the ranking matters. LCP under 2.5 s, INP under 200 ms, CLS under 0.1.

The largest lever is usually the same as the images chapter: serve the right size, in the right format, with dimensions, and do not lazy-load the hero.

## Accessibility is SEO

Alt text, headings, and link text are read by crawlers and by assistive technology. A page with no headings and no alt text ranks worse and is unusable for some visitors.

```html
<img src="shelving.avif" alt="Steel shelving unit, five tiers, 180cm">
```

## Internationalisation

```html
<html lang="en-GB">
<link rel="alternate" hreflang="de" href="https://acme.de/produkt/4410">
<link rel="alternate" hreflang="x-default" href="https://acme.example/products/4410">
```

`lang` on `<html>` affects pronunciation, hyphenation, and translation offers. `hreflang` tells search engines which language version to serve.

## What not to do

- **Keyword stuffing**: reads badly and is penalised.
- **Hidden text**: a spam signal, and invisible to users.
- **Cloaking**: different content to crawlers than to users, which is a manual action waiting to happen.
- **Buying links**: the fastest route to a penalty.
- **Duplicate pages without canonicals**: the versions compete with each other.

## A checklist per page

- Unique `<title>` and description.
- One `<h1>`, and heading levels in order.
- Canonical URL, and an OG image that renders.
- Structured data where the type exists, validated.
- `lang` set, and `hreflang` for translations.
- `noindex` on staging and on thin or private pages.
- LCP under 2.5 s on a throttled profile.
- Alt text on meaningful images, empty alt on decorative ones.

:::practice "Make a page findable"
1. Write a unique title and description for three pages.
2. Add Open Graph tags and preview the card in a debugger.
3. Add `Product` or `Article` JSON-LD and validate it.
4. Add a `robots.txt` and a `sitemap.xml` for the site.
5. Confirm the main content appears in the initial HTML response (`curl`).
6. Fix alt text and heading order, then re-run Lighthouse's SEO and accessibility audits.
:::

:::resources
WATCH | Metadata: how the page is described to machines — lecture (search: web fundamentals http) | https://www.youtube.com/results?search_query=web+fundamentals+http+metadata+page+described+machines | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- Every page has a unique title, description, and canonical URL.
- Structured data matches the visible page, and staging is `noindex`.
- Key content is present in the server response, not only after hydration.
:::
