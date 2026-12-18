# Images: most of the bytes, most of the slowness

> A typical page is 2 MB, and 1.5 MB of it is images. Choosing the format, the size, and the loading strategy is the single largest performance decision on a content page.

## Format

| Format | Use for | Notes |
|---|---|---|
| AVIF | photos, hero images | smallest, slowest to encode, wide support now |
| WebP | photos, fallback | good compression, universal support |
| JPEG | photos, legacy | safe fallback only |
| PNG | logos, screenshots with text | large; use only when lossless matters |
| SVG | icons, diagrams, logos | resolution-independent, styleable |
| GIF | nothing | use video or WebP |

```html
<picture>
  <source type="image/avif" srcset="/hero-800.avif 800w, /hero-1600.avif 1600w" sizes="100vw">
  <source type="image/webp" srcset="/hero-800.webp 800w, /hero-1600.webp 1600w" sizes="100vw">
  <img src="/hero-800.jpg" srcset="/hero-800.jpg 800w, /hero-1600.jpg 1600w"
       sizes="100vw" width="1600" height="900" alt="Warehouse floor at shift change">
</picture>
```

That is the correct hero image. Most of this chapter explains why each part is there.

## Size, not just format

A 4000 px wide photo displayed at 400 px costs 10× the bytes for no visible gain. `srcset` with `sizes` lets the browser pick.

- **`srcset` widths** describe the file sizes available.
- **`sizes`** describes the display width at each breakpoint. Getting `sizes` wrong is the most common reason `srcset` does nothing.

```html
<img srcset="/thumb-200.jpg 200w, /thumb-400.jpg 400w"
     sizes="(min-width: 900px) 400px, 200px" src="/thumb-400.jpg" alt="">
```

The browser picks based on the viewport, the DPR, and the network — it does the work if you describe the layout honestly.

## Dimensions and layout shift

Every `<img>` needs `width` and `height` attributes, or an aspect ratio in CSS. Without them, the browser reserves zero space and the page jumps when the image arrives.

```css
img { max-width: 100%; height: auto; }
```

```html
<img src="..." width="800" height="450" alt="...">
```

The browser computes the aspect ratio from the attributes and reserves the box, then scales it responsively with CSS. This is the fix for most CLS on content pages.

## Loading strategy

```html
<img src="hero.avif" fetchpriority="high" alt="...">      <!-- LCP element -->
<img src="below.avif" loading="lazy" decoding="async" alt="...">
```

- **`loading="lazy"`** defers offscreen images. Never on the LCP element; it delays the thing users see first.
- **`fetchpriority="high"`** on the hero, so it competes with scripts for bandwidth.
- **`decoding="async"`** keeps image decode off the main thread.
- **`preload`** a hero that CSS or JS would otherwise discover late.

```html
<link rel="preload" as="image" href="/hero-1600.avif" imagesrcset="..." fetchpriority="high">
```

## Background images

A hero set in CSS is discovered late, after HTML and CSS parse. Either preload it, or use an `<img>` with `object-fit: cover` instead.

```css
.hero { background: url(hero.avif) center / cover; }
@media (min-width: 800px) { .hero { background-image: url(hero-1600.avif); } }
```

No `srcset` negotiation for backgrounds; you write the breakpoints yourself. That is a reason to prefer `<img>`.

## Icons: SVG, inline

```html
<svg viewBox="0 0 24 24" aria-hidden="true"><path d="..."/></svg>
```

- **Inline SVG** for icons that need `currentColor`, hover states, or animation.
- **An SVG sprite** (`<symbol>` + `<use>`) for many icons, so the file is cached once.
- **Font icons** are legacy: poor accessibility and rendering.

Size with `width`/`height` in CSS, and keep `viewBox` so scaling is clean.

## Video

```html
<video controls preload="metadata" poster="frame.jpg" width="1280" height="720" playsinline>
  <source src="clip.webm" type="video/webm">
  <source src="clip.mp4" type="video/mp4">
</video>
```

- **`preload="metadata"`**, not `auto`: metadata only until the user presses play.
- **`poster`** so the frame is not blank.
- **`playsinline`** or iOS opens fullscreen.
- **Captions** with `<track kind="captions">`; transcripts for autoplaying marketing video.

A background video with `autoplay muted loop playsinline` should be under ~5 MB, or it delays everything. Respect `prefers-reduced-motion` and provide a still alternative.

## Fonts

Fonts are media too, and a late font causes a visible swap.

```css
@font-face {
  font-family: "Inter";
  src: url("/fonts/inter-latin.woff2") format("woff2");
  font-display: swap;
  unicode-range: U+0000-00FF;
}
```

- **`woff2` only**; the others are legacy.
- **Subset** to the characters and languages you use.
- **`font-display: swap`** shows fallback text immediately; `optional` avoids a reflow entirely for non-critical fonts.
- **Preload one font**, the one used in the hero heading. Preloading five is a self-inflicted delay.

```html
<link rel="preload" href="/fonts/inter-latin.woff2" as="font" type="font/woff2" crossorigin>
```

`crossorigin` is required even for same-origin font preloads; without it the browser fetches twice.

## Responsive media in CSS

```css
.media { aspect-ratio: 16 / 9; object-fit: cover; width: 100%; }
```

`aspect-ratio` with `object-fit` handles the classic fixed-height image without distortion, and it reserves layout space.

## Measuring

- **Network panel**: sort by Size, descending. The top three are usually images.
- **Lighthouse**: "properly size images" and "serve images in modern formats" are the two findings worth acting on.
- **The largest image** is usually the LCP element. Fix that one first.

## A pipeline

1. Export at 2× the largest display size (not 4×).
2. Generate AVIF and WebP at 2–3 widths.
3. Write `srcset`, `sizes`, `width`, `height`.
4. Lazy-load everything below the fold.
5. Preload the hero.

An image CDN does 1–3 automatically with URL parameters, which is the cheapest way to get this right at scale.

:::practice "Fix the images"
1. Measure the page weight; list the top three images.
2. Convert one to AVIF with a WebP fallback and compare bytes.
3. Add `srcset` and `sizes` and verify the browser picks a smaller file at a narrow viewport.
4. Add width and height to every image and remove the layout shift.
5. Set `fetchpriority="high"` on the hero and lazy-load the rest; re-measure LCP.
6. Subset a font, preload it with `crossorigin`, and check for a double fetch.
:::

:::resources
WATCH | Images: most of the bytes, most of the slowness — lecture (search: web fundamentals http) | https://www.youtube.com/results?search_query=web+fundamentals+http+images+most+bytes+most+slowness | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- Images are modern-format, correctly sized, and have intrinsic dimensions.
- The LCP image is never lazy-loaded and is prioritised.
- Fonts are subset, `woff2`, and preloaded once with `crossorigin`.
:::
