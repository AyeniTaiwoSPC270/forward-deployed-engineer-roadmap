# Images, fonts, and assets

> A modern app ships a few megabytes of assets and downloads ten times more. Every one of those bytes is a decision about the user's storage, battery, and data plan.

## The app bundle budget

Store limits are generous and user patience is not. A 150 MB download is refused on a weak connection and uninstalled the first time storage is short.

A sane budget for a business app:

| Item | Budget |
|---|---|
| JavaScript bundle (Hermes) | 2–4 MB |
| Fonts | under 1 MB |
| Icons and images bundled | under 5 MB |
| Native libraries | dominated by the SDK; keep modules to what you need |
| Total iOS download | under 60 MB |
| Total Android download | under 30 MB |

Measure the real artefact, not the estimate. `npx expo export` and the EAS build summary both report sizes; check them at each release and treat a jump as a defect.

## JavaScript bundle size

Hermes compiles your JavaScript ahead of time and ships bytecode, which is faster and smaller than source. Beyond that:

- Remove unused dependencies; a single large date or chart library can cost a megabyte.
- Prefer tree-shakeable imports (`import { x } from 'y'`, not `import * as`).
- Check for duplicate versions of a library in the lockfile.
- Split rarely used screens with lazy imports where the router supports it.
- Turn on the production transform (drop `console`, minify, inline constants).

The bundle size report is a build artefact. Put it in the release checklist.

## Fonts

Custom fonts are a common source of a slow first frame and a big bundle.

- Include only the weights you use. Each weight is a separate file, 60–200 KB.
- Prefer variable fonts when the platform supports them; one file, all weights.
- Load fonts before rendering text, or use the platform font for the first frame to avoid a flash of invisible text.
- Do not bundle a font to use it in one heading; use a platform font.
- Subset fonts to the character sets you need when size matters, and check the licence.

```ts
// load before the router renders content
const [loaded] = useFonts({ Inter: require('./assets/Inter.ttf') });
if (!loaded) return <Splash />;
```

## Bundled versus downloaded assets

Rule: bundle what is needed to open the app, download the rest.

- **Bundled**: the icon, splash, a few empty-state illustrations, the font.
- **Downloaded and cached**: product photos, site plans, help images, tour images.
- **Never bundled**: anything that changes per client or per month.

For client-specific branding (a logo, a colour, a splash), do not build a new binary per client if you can avoid it. Fetch a small theme file at first launch and cache it, with a default in the bundle. That one decision can save a store submission per client.

## Image formats and sizing

- **JPEG** for photographs; quality 0.7–0.8 is usually indistinguishable.
- **WebP** for photographic content where supported; 25–35% smaller.
- **PNG** only for flat graphics with transparency; otherwise use SVG.
- **SVG** for icons and illustrations, rendered as vectors.
- **AVIF** where the platform supports it, for hero images.

Serve the size the screen needs:

- At 3× density, a 360 pt wide image needs 1080 px, not 4000.
- Use `resizeMode` correctly; do not download a large image and scale it down with a transform.
- Preload the next screen's hero image if the transition depends on it.

## The asset pipeline

A repeatable pipeline beats hand-made files:

1. Source art in a design folder, named by purpose.
2. A script generates icon sets, splash screens, and density variants.
3. The script checks sizes and fails the build on a file over budget.
4. The output goes to `assets/generated/`, which is committed.
5. The README says how to regenerate.

The icon set alone has a dozen required sizes per platform; generating them removes a class of review rejection.

## Storage and cache on the device

Downloaded assets need a home and a limit:

- Cache directory, bounded by an LRU budget.
- Content-addressed filenames, so a changed asset is a new file.
- A manifest with versions for offline packs.
- A clear action to free space, for users on 16 GB phones.

Do not assume free space. Check before downloading a large pack and tell the user the size.

## The review-time details

Assets affect store review more than people expect:

- App icons must be opaque, without transparency, and correct at every size.
- iOS requires an app icon set in the asset catalog; missing entries are a validation error.
- Splash screens must not show a placeholder.
- Screenshots in the store listing must match the current UI, or the listing is rejected as misleading.

These are small, and each one can cost a week.

:::practice "Weigh the bundle"
1. Build a production bundle and record the JS size and total download.
2. List every dependency over 200 KB and justify or remove it.
3. Harness the fonts: keep two weights and measure the saving.
4. Generate the icon set from one source and check the sizes.
5. Add a build step that fails if the bundle exceeds your budget.
:::

:::resources
WATCH | Images, fonts, and assets — bundle size and delivery (search: react native app size optimization images fonts hermes) | https://www.youtube.com/results?search_query=react+native+app+size+optimization+images+fonts+hermes | state your bundle budget
READ | Expo documentation, "App icons" and "Splash screen" | — | check the icon set
:::

:::checklist
- Bundle size is measured at each release and has a stated budget.
- Fonts are limited to the weights used, and loaded before text renders.
- Images are served at display size and density, in a modern format.
- Client branding is fetched as a theme, not compiled per client.
- Icons, splash, and screenshots meet the stores' exact requirements.
