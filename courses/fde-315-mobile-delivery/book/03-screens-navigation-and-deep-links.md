# Screens, navigation, and deep links

> Every screen in a mobile app is an entry point. A link, a push, a cold start from the home screen, or a restored tab can land anywhere, and each must arrive somewhere sensible.

## Navigation is state you did not write

On the web, the URL is the state. A link goes to a document. On mobile, the navigation stack is state the operating system, the user, and your app all mutate. The back button on Android is a hardware gesture with platform rules. A push notification can open a screen deep in the tree. A cold start can restore the last tab or land on a link.

Expo Router makes this explicit: the file tree under `app/` is the route tree, the path is the route, and every screen has a URL even if nobody types it. That single decision removes an entire class of bugs, because deep linking and internal navigation become the same mechanism.

```text
app/
  _layout.tsx                 # root providers
  (auth)/sign-in.tsx
  (app)/_layout.tsx           # requires session
  (app)/(tabs)/_layout.tsx
  (app)/(tabs)/index.tsx      # /  -> today
  (app)/(tabs)/orders.tsx     # /orders
  (app)/orders/[id].tsx       # /orders/123
  (app)/orders/[id]/edit.tsx  # nested detail
  +not-found.tsx              # unmatched route
```

Groups in parentheses do not appear in the path but do share a layout. That is how you separate signed-in from signed-out areas without polluting URLs.

## Three kinds of link

- **Custom scheme**: `myapp://orders/123`. Works without a domain, easy to configure, spoofable by any other app that claims the scheme. Treat the payload as untrusted input.
- **Universal link (iOS) / App link (Android)**: `https://app.example.com/orders/123`. Verified through the domain, opens the app when installed and the website when not. This is what you want for email and marketing.
- **In-app navigation**: the same routes, handled by the router without leaving the app.

Configure verification properly. iOS needs the associated domains entitlement and an `apple-app-site-association` file served over HTTPS with the right content type. Android needs `intentFilters` with `autoVerify` and an `assetlinks.json` with the signing certificate fingerprint. Get the fingerprint wrong and verification silently fails: links open the browser and nobody notices until a client complains.

## Cold start is the hard case

A warm deep link lands in a running app with state. A cold start launches the process and the router resolves the URL before your session is restored. The sequence matters:

1. The process starts and the router parses the incoming URL.
2. The root layout mounts and starts restoring the session from secure storage.
3. The router tries to render `/orders/123`, which needs an authenticated user.
4. If your guard redirects to sign-in immediately, the intended destination is lost.

The fix is to hold navigation until the session state is known. Render a splash or an empty view while restoring, then navigate to the intended route, with the original URL carried through a return parameter.

```ts
// _layout.tsx (sketch)
const [session, setSession] = useState<Session | null | undefined>(undefined);
useEffect(() => { restoreSession().then(setSession); }, []);
if (session === undefined) return <Splash />;      // still restoring
// guards now see a real value
```

Two more cold-start rules. First, never navigate from a module top level; wait for the root to mount. Second, handle the same URL arriving twice, because the OS can deliver it during launch and again after mount. Make the handler idempotent.

## Parameters are untrusted input

A link from an email or another app is attacker-controlled. `myapp://orders/../../admin` or `?tab=<script>` should never reach a screen unvalidated.

- Parse and validate every segment against a known type.
- Reject unknown routes to `+not-found` with a useful screen and a way home.
- Never pass arbitrary JSON through a link and trust it.
- Do not put tokens in URLs; they end up in logs, screenshots, and referrers.
- If a link names a record the user cannot see, show "not available" rather than a crash or a blank screen.

## The back stack contract

Mobile users expect the back gesture to take them to the previous screen, and they expect it to leave the app only from the root. Broken back behaviour is one of the most common reasons an app feels wrong.

Rules that hold up:

- Every screen is reachable from somewhere, and back from it returns there.
- A tab switch does not stack: switch back to the tab and you are where you left it.
- After completing a flow, replace the current screen rather than pushing, so back does not return into a form that was already submitted.
- On Android, hardware back must close modals before it pops the stack.
- On a deep link, the back stack is built so the user can reach home in one or two presses, usually by setting an initial route.

Expo Router exposes `router.back()`, `router.replace()`, `router.dismissTo()`, and `unstable_settings.initialRouteName` for exactly this. Use them deliberately; do not let the default stack grow unbounded.

## Links you must test

A link matrix is a short list of combinations, and each one is a real failure in production:

| Variant | Why it breaks |
|---|---|
| Cold, signed out | session restore races the route |
| Cold, signed in | route renders before data loads |
| Warm, different user | stale cache shows another user's data |
| From push | payload shape differs from a URL |
| From email in a browser | universal link verification |
| Invalid id | unhandled rejection or a crash |
| Expanded link on iPad | split view layout |

Test the matrix on both platforms. The iOS and Android behaviours differ enough that a pass on one says little about the other.

:::practice "Build the link matrix"
1. Add three routes: `/`, `/orders`, `/orders/[id]`.
2. Configure the custom scheme and one universal link pattern.
3. Build a table with the seven variants above and run each on a real device.
4. Fix the cold-start signed-out case with a splash gate and a return parameter.
5. Record what `+not-found` shows for an unknown id.
:::

:::resources
WATCH | Navigation and deep links — stacks, universal links, and cold start (search: expo router deep linking universal links tutorial) | https://www.youtube.com/results?search_query=expo+router+deep+linking+universal+links+tutorial | draw the cold start sequence
READ | Expo Router documentation, "Linking" and "Authentication" | — | check your `initialRouteName`
:::

:::checklist
- Every screen has a route, and every route has a defined guard.
- Session restore happens before any guard redirect.
- Universal link verification is tested on both platforms, not assumed.
- Link parameters are validated and unknown ids show a useful screen.
- Back behaviour is checked on Android hardware back, modals, and deep links.
