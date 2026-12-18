# The build: from source files to something a browser runs

> The build is invisible until it is slow, broken, or shipping a secret. Understanding it turns a mysterious pipeline into five steps you can reason about.

## What a build does

1. **Transform**: TypeScript to JavaScript, JSX to function calls, modern syntax to a target the browsers support.
2. **Resolve**: follow imports across files and packages.
3. **Bundle or not**: combine modules, or keep them separate for native ESM.
4. **Optimise**: minify, tree-shake unused code, split chunks, hash filenames.
5. **Emit**: write assets, HTML, and a manifest.

Vite does 1–2 in development with native ESM (fast, no bundling), and 3–5 for production with Rollup. That difference explains why dev is instant and the production build takes a minute.

## Configuration that matters

```ts
// vite.config.ts
export default defineConfig({
  build: {
    target: "es2020",
    sourcemap: true,
    rollupOptions: {
      output: {
        manualChunks: {
          vendor: ["react", "react-dom"],
          charts: ["recharts"],
        },
      },
    },
  },
  define: {
    __BUILD_TIME__: JSON.stringify(new Date().toISOString()),
  },
});
```

Four settings worth understanding.

**`target`**: the oldest browser you support. Lower means more transformation, bigger output. `es2020` covers everything current.

**`sourcemap`**: ship them, but privately. They are essential for debugging production errors, and they expose your source — upload them to the error tracker and serve them with access control, not on the public CDN.

**`manualChunks`**: split vendor code from app code so a deploy does not invalidate the vendor cache. The biggest caching win available.

**`define`**: compile-time constants. Useful for a build id or a version string.

## Environment variables

Only variables prefixed with `VITE_` (or the framework's equivalent) reach the client. That is a safety feature, and it is not absolute.

```ts
const apiUrl = import.meta.env.VITE_API_URL;
```

**Anything in the client bundle is public.** A "secret" API key in a `VITE_` variable is in the JavaScript, readable by anyone. The only safe place for a secret is a server.

**Fail fast on missing configuration**: validate at startup, so a missing URL is a build error rather than a runtime `undefined`.

```ts
const env = z.object({ VITE_API_URL: z.string().url() }).parse(import.meta.env);
```

**Per-environment builds**: staging and production should be separate build artefacts with separate config, not one bundle that switches on the hostname.

## Bundle size, measured

```bash
npx vite build --mode production
npx vite-bundle-visualizer
```

The numbers to watch:

- **Initial JS under ~200 KB gzipped** for a fast first load on a mid-range phone.
- **No single chunk over ~300 KB** unless it is lazily loaded.
- **Duplicate dependencies** in the visualiser: two versions of a library, or a library included twice through different paths.

The usual causes of a big bundle: a full icon set imported instead of individual icons, a date library with all locales, a chart library loaded on the login page, or a `lodash` import that pulls the whole build.

```js
import { debounce } from "lodash-es";   // tree-shakeable
import debounce from "lodash/debounce"; // also fine
import _ from "lodash";                 // pulls everything
```

## Code splitting, in practice

Three split points, in order of value:

**Routes**: the initial page should not carry the settings screen.

**Heavy widgets**: charts, rich text editors, maps, PDF viewers.

**Rare flows**: an export dialog, an admin panel.

```tsx
const Chart = lazy(() => import("./Chart"));
{showChart && <Suspense fallback={<ChartSkeleton />}><Chart data={data} /></Suspense>}
```

Prefetch the chunk on intent so the split costs nothing perceptible:

```tsx
onMouseEnter={() => import("./Chart")}
```

## Assets

- **Images**: use modern formats (WebP/AVIF), size them to the display size, and set `width`/`height` to avoid layout shift.
- **Fonts**: `font-display: swap`, self-host, subset to the characters used, and preload the one used above the fold.
- **SVG**: inline for icons you need to colour, as files for illustrations.
- **Hashing**: filenames include a content hash so they can be cached forever; `index.html` is never cached.

```css
@font-face {
  font-family: "Inter";
  src: url("/fonts/inter.woff2") format("woff2");
  font-display: swap;
}
```

## Source maps and error reporting

A production stack trace without source maps is `a.b is not a function` at `main.7f3c.js:1:48213`. With them, it is the component and line you wrote.

```ts
Sentry.init({ dsn, release: __BUILD_TIME__, integrations: [new Sentry.Replay()] });
```

Upload maps during the build, tag them with the release, and keep them private. The release id is what connects an error to the deploy that caused it.

## Caching and deploy

Static assets with content hashes: `Cache-Control: public, max-age=31536000, immutable`.

`index.html`: `Cache-Control: no-cache`, so a deploy is picked up on the next load.

The failure mode of getting this backwards: users keep an old `index.html` pointing at deleted assets, and the app fails to load with 404s until they hard-refresh. The fix is the two headers above, plus keeping the previous deploy's assets for a while.

## CI for the frontend

A minimal pipeline, in order of speed:

1. **Type check** (`tsc --noEmit`) — the fastest useful check.
2. **Lint** — catches the mechanical issues.
3. **Unit tests** — component logic.
4. **Build** — catches import and config errors.
5. **Bundle size check** — fail on a regression above a threshold.
6. **E2E smoke** — three critical flows on the built artefact.

Fail fast: type check first, because it catches the most per second.

## The build you can explain

If a build takes four minutes and nobody knows why, the fix is measurement, not a bigger machine: log the time per plugin, check for a full type-check inside the bundler, and look for a dependency being re-transformed on every change.

A build under 30 seconds locally and under 3 minutes in CI is achievable for most apps, and it changes how often people commit.

:::practice "Shrink a build"
1. Build for production and record the initial bundle size.
2. Run the visualiser; find the three largest dependencies.
3. Replace one with a smaller import; measure again.
4. Split a heavy widget with `lazy` and measure the initial chunk.
5. Add `manualChunks` for vendor code; verify the vendor hash is stable across app changes.
6. Upload source maps and confirm a production error is readable.
:::

:::resources
WATCH | The build: from source files to something a browser runs — lecture (search: frontend engineering react) | https://www.youtube.com/results?search_query=frontend+engineering+react+build+source+files+something+browser+runs | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- Initial JS is under ~200 KB gzipped, and heavy widgets are lazy-loaded.
- No secret is in a client environment variable, and config is validated at build time.
- Hashed assets are immutable-cached while `index.html` is not.
:::
