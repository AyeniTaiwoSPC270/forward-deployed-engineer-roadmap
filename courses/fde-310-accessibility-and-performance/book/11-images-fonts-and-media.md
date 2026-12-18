# Images, fonts, and media

> Images are usually the largest bytes on a page and the easiest to fix. Fonts are usually the second and the most invisible. Both are solved by decisions made once, in a build pipeline, rather than page by page.

## The image pipeline

A modern pipeline is three steps, all automated:

1. **Source control.** Keep originals out of the repository or in an `assets/src` folder that is not built. A 12 MB photo committed to git is a permanent cost to every clone.
2. **Transformation at build time.** Generate AVIF and WebP at 2–4 widths (e.g. 400, 800, 1600, 2400) with a single quality target (AVIF q≈50, WebP q≈75), and store dimensions.
3. **Delivery.** Serve through a component that writes `srcset`, `sizes`, `width`, `height`, `loading`, and `fetchpriority` correctly.

A framework component (`next/image`, `@nuxt/image`, or a local wrapper) does step three, but only if the props are right. The wrapper enforces the defaults; it cannot guess the layout.

## Choosing widths and sizes

The `sizes` attribute must describe the CSS layout, not the design file:

```html
<img
  src="/img/card-800.avif"
  srcset="/img/card-400.avif 400w, /img/card-800.avif 800w, /img/card-1600.avif 1600w"
  sizes="(min-width: 1024px) 33vw, (min-width: 640px) 50vw, 100vw"
  width="800" height="450" alt="Order confirmation screen" loading="lazy" decoding="async">
```

A wrong `sizes` value is the most common image defect: the browser downloads a 1600px image for a 300px slot, wasting 80% of the bytes. It is also invisible in development on a fast connection, which is why a slow-connection test is part of the routine.

Always set `width` and `height` (or an aspect ratio) — this reserves space and eliminates the layout shift that otherwise dominates CLS.

## Art direction and cropping

Responsive images are not only about size. A wide hero cropped to a portrait phone loses its subject. `<picture>` handles that:

```html
<picture>
  <source media="(min-width: 768px)" srcset="/hero-wide.avif" width="1600" height="700">
  <source srcset="/hero-tall.avif" width="800" height="1000">
  <img src="/hero-fallback.jpg" alt="..." width="800" height="1000">
</picture>
```

Use sparingly: each `<source>` is another decision for the build, and layout shift appears when the aspect ratios differ between breakpoints.

## What to do about existing assets

For a real product with hundreds of images, the audit order is by weight, not by page:

1. List every image over 100 KB in production, with its rendered dimensions.
2. Fix the top twenty by bytes: recompress, resize, convert.
3. Fix the pattern for the rest: the component, the build step, the CDN transformation.
4. Add a CI check that fails on any new image over a threshold, or an automated optimisation in the pipeline.

CDN-side transformation (Cloudflare Images, Imgix, Cloudinary, or a self-hosted resizer) removes the build step entirely and is often the right answer for user-uploaded content, where you cannot pre-generate.

## Fonts: the invisible delay

Fonts affect text rendering, which is usually the LCP element. The full set of decisions:

**How many.** Two families maximum, four weights maximum. Each weight is a file, and each file is a render delay.

**Which format.** WOFF2 only. WOFF is a fallback for browsers nobody supports any more.

**Subsetting.** Include only the Unicode ranges you use. For Latin-only sites, that halves the file. For CJK, subsetting is mandatory; a full CJK font is 5–15 MB.

**Loading.** `font-display: swap` with metric-matched fallbacks, or `optional` for text where a flash is unacceptable and the fallback is close enough.

**Preloading.** Preload the single font used above the fold. Preloading four creates a bandwidth queue that delays the hero image.

```html
<link rel="preload" href="/fonts/inter-var-latin.woff2" as="font" type="font/woff2" crossorigin>
```

**Fallback metrics.** The `swap` flash causes layout shift. Modern CSS fixes it:

```css
@font-face {
  font-family: 'InterFallback';
  src: local('Arial');
  size-adjust: 107%;
  ascent-override: 90%;
  descent-override: 22%;
  line-gap-override: 0%;
}
```

Tools generate these values from the font file; hand-tuning is guesswork.

## Variable fonts, honestly

A variable font can replace four weights with one file: often a win. But a variable font with a wide axis range can be larger than two static weights, and some renderers handle `font-variation-settings` in ways that break fallback. Measure both.

The reliable middle: a variable font with a narrow, single-axis range (weight only), subset, WOFF2, preloaded. Anything beyond that needs a measurement, not a preference.

## Video

Video is the heaviest asset a page can ship and the most commonly wasted:

- **Never autoplay a large video above the fold.** Use a poster image, and load the video on interaction.
- **Use the right container**: H.264/MP4 for compatibility, AV1 or HEVC for smaller files where supported, via `<source>` order.
- **Set `preload="none"`** for anything not immediately played.
- **Serve from a CDN with range requests**, never from the app server.
- **Captions and transcript** are required (previous chapter), and they are also smaller than the video by orders of magnitude.

For a demo recording handed to a client, a 30 MB screen capture is a delivery problem: compress to under 10 MB, or upload to a platform and share a link with captions.

## SVG and icons

SVG icons are tiny and scale, but:

- **Inline** the ones used above the fold (no extra request), and sprite the rest.
- **Strip metadata** from exported SVGs; design tools add editor cruft.
- **Declare `viewBox`**, and set `width`/`height` to avoid layout shift.
- **Decorative icons** get `aria-hidden="true"`; meaningful icons need a title or adjacent text.
- **Never** ship a 200 KB icon font for twelve icons.

## The asset budget

| Asset | Budget |
|---|---|
| Hero image | ≤ 200 KB AVIF |
| Content image | ≤ 100 KB, at its rendered width |
| Fonts total | ≤ 120 KB, ≤ 4 files |
| Icon set | ≤ 30 KB total |
| Above-fold video | none (poster only) |

Wire these into CI: a build step that lists every asset over budget and fails the build. It catches the 12 MB PNG that somebody dropped into the homepage at 5 p.m. on a Friday, which is the single most common performance regression in real teams.

:::practice "Rebuild the image and font pipeline"
1. List every image asset over 100 KB in a project, with rendered size and actual size.
2. Convert the top five to AVIF at the correct widths; measure the before and after bytes.
3. Rewrite the usage with a component that sets `srcset`, `sizes`, dimensions, and priority correctly.
4. Subset the fonts, add `font-display`, preload one, and generate fallback metrics.
5. Add an asset budget check to the build and prove it fails on an oversized file.
:::

:::resources
WATCH | Image optimisation and font loading for performance (search: responsive images srcset AVIF font subsetting preload) | https://www.youtube.com/results?search_query=responsive+images+srcset+AVIF+font+subsetting+preload+performance | measure your largest image
READ | the chapter once more after the video | — | find the image served at 5× its slot
:::

:::checklist
- Images are generated at multiple widths, in AVIF/WebP, with correct `sizes`.
- Every image has intrinsic dimensions; heroes are eager and priority-high.
- Fonts are WOFF2, subset, limited in count, preloaded once, and metric-matched.
- Video is poster-first, `preload="none"`, captioned, and CDN-served.
- Asset budgets are enforced in the build, not in review.
