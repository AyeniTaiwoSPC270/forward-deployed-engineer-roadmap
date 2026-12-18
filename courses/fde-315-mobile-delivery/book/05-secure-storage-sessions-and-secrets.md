# Secure storage, sessions, and secrets

> A phone is a hostile environment that the user also owns. Anyone can read your binary, attach a debugger to a rooted device, and inspect every file the app wrote. Design for that.

## What the threat model actually is

Client work rarely needs nation-state resistance. It needs these four properties:

- **A lost phone does not leak the account.** Tokens are encrypted at rest and expire.
- **A stolen binary does not reveal server secrets.** No API keys with broad scope in the app.
- **A third-party app cannot read your data.** Private storage, no world-readable files, no exported components unless intended.
- **A tampered copy cannot act for the user.** Server-side checks on every privileged action.

Write that down and show it to the client. It sets expectations and it is the argument for every security decision that costs money.

## Where tokens live

Tokens belong in `expo-secure-store`. It uses the iOS Keychain and Android's Keystore-backed encrypted storage. The API is small:

```ts
await SecureStore.setItemAsync('session', JSON.stringify(tokens), {
  keychainAccessible: SecureStore.WHEN_UNLOCKED_THIS_DEVICE_ONLY,
});
const raw = await SecureStore.getItemAsync('session');
```

Points that matter in practice:

- **`WHEN_UNLOCKED_THIS_DEVICE_ONLY`** keeps the token out of iCloud and device backups, and off a locked device. Slower to read on launch; choose it for work apps.
- **Size limit.** Values above roughly 2 KB can fail on Android. Store a short reference, not a large blob.
- **No migration path.** Deleting the app deletes the keychain item on iOS in most cases, but not always; a reinstall can keep it. Do not assume the token is gone.
- **Biometric gating** is available via authentication prompts. Use it for high-value operations, not for every launch.

Never write a token to `AsyncStorage`, a log line, a crash breadcrumb, or a URL. All four happen by accident; grep for them in review.

## The session lifecycle

A session is not a boolean. It is a small state machine, and each state needs a defined screen:

| State | Meaning | Screen |
|---|---|---|
| unknown | reading secure storage | splash, no navigation |
| signed out | no valid tokens | sign in |
| signed in | access token valid | app |
| refreshing | access token expired, refresh in flight | app, with requests queued |
| expired | refresh rejected | sign in, with a reason |
| offline-signed-in | token present, no network | app, read-only until sync |

The bug to avoid is the refresh stampede: ten requests fail at once, ten refreshes fire, and the backend revokes the session. Serialise the refresh: one promise, everyone awaits it.

```ts
let refreshInFlight: Promise<Tokens> | null = null;
function refresh() {
  refreshInFlight ??= doRefresh().finally(() => { refreshInFlight = null; });
  return refreshInFlight;
}
```

Also queue writes that fail during refresh, and retry them once, not forever. A refresh loop looks like an app that drains battery and produces 401s in the logs.

## PIN, biometrics, and the offline window

Field apps often need to open without a network. The pattern:

1. First sign-in online issues an access token, a refresh token, and a local PIN hash.
2. On later launches, the app unlocks with the PIN or biometrics, using the local hash.
3. The access token may be expired; reads come from the local database.
4. Writes queue in the outbox and flush when the network returns.
5. After N days offline, or M failed PIN attempts, require a fresh online sign-in.

Make the offline window explicit in the contract: "the app unlocks offline for 7 days; after that, a network connection is needed." Clients accept a stated limit; they do not accept a surprise lockout during a site visit.

## Secrets that must not be secrets

The app binary is public. Anything in `app.json`, `process.env` baked at build time, or a bundled `.env` can be extracted in minutes with `strings` and a hex editor.

So:

- API keys that identify the app but grant nothing (a Mapbox token with a URL restriction) are acceptable, if restricted.
- Keys that grant access (a payment secret, a service role key, an admin token) never ship in the app.
- Anything that needs a secret goes through your backend, which holds the secret and authorises the user.
- Certificate pinning raises the cost of interception but can brick the app when a certificate rotates. If you pin, pin a backup and ship a kill switch.

The test: if this string were published on a forum tomorrow, what could an attacker do with it? If the answer is more than "make requests as themselves", it does not belong in the app.

## Device integrity and tampering

Rooted and jailbroken devices, emulators, and instrumented builds are a fact of life. You cannot prevent them; you can raise the cost and detect the obvious cases:

- Use `expo-device` and platform checks to flag emulators on production builds, and send a signal to your backend.
- Do not rely on client-side checks for authorisation; a modified client will skip them.
- Validate every write server-side, including ownership and role.
- Rate-limit per account, not per device, so a fresh install does not reset the counter.

This is where a forward deployed engineer earns trust: knowing which controls are real and which are theatre, and saying so plainly instead of shipping a "secure" badge.

## Logging is a leak channel

Mobile crash logs and analytics leave the device and land in third-party systems. Audit what you send:

- Never log tokens, full request bodies, or personal data.
- Scrub URLs, because query strings carry identifiers.
- Turn off verbose logging in release builds at the logger level, not by remembering to delete calls.
- Check the crash reporter's default breadcrumbs; some capture network requests and file paths.

:::practice "Attack your own app"
1. Run a release build and extract strings from the binary. Find every key and endpoint.
2. Check where the session token is stored, and prove it is not in `AsyncStorage`.
3. Force a token expiry, then fire five parallel requests and count the refresh calls.
4. Add a seven-day offline unlock window with a PIN and test the lockout.
5. Write the four-property threat model for your app in half a page.
:::

:::resources
WATCH | Secure storage and sessions — keychain, refresh, and offline unlock (search: react native secure storage session refresh token tutorial) | https://www.youtube.com/results?search_query=react+native+secure+storage+session+refresh+token+tutorial | explain the refresh stampede
READ | OWASP Mobile Application Security Testing Guide, "Data Storage" | — | check your app against MASVS-STORAGE
:::

:::checklist
- No secret that grants access ships in the binary.
- Tokens live in secure storage with the right accessibility class.
- Refresh is serialised, and failed writes are queued once.
- The offline unlock window is stated and enforced.
- Logs and crash reports contain no tokens or personal data.
