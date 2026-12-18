# Push notifications

> Push is best effort and it is not yours to guarantee. Payloads arrive late, out of order, duplicated, or never, and the tap must still land the user in the right place.

## The delivery chain you do not control

A push travels through more parties than any other part of your app:

1. Your server asks APNs (iOS) or FCM (Android) to deliver.
2. The provider queues, throttles, and delivers to the device when it can.
3. The OS displays it, subject to the user's settings, focus mode, and battery rules.
4. The tap launches or foregrounds your app with a payload.

Every step can drop or delay the message. There is no guaranteed delivery, no guaranteed order, and no reliable "delivered" signal. Design as if push is a hint that arrives eventually, and the app will be correct when it does not.

## The three permissions are not one

On iOS, the user grants notification permission explicitly, and it can be provisional, denied, or granted with limitations (alerts only, no sound). On Android 13 and later, `POST_NOTIFICATIONS` is also a runtime permission. On both, the OS can revoke it later.

Never assume permission. Read it, and have a fallback:

- If denied, in-app messages and an unread badge inside the app still work.
- Show a "notifications are off" state with a one-tap path to settings.
- Do not nag on every launch; ask at a moment when the value is obvious.

## Tokens are device+install scoped

A push token identifies an install, not a user. It changes on reinstall, restore, OS update, and sometimes for no reason. The server must:

- Store tokens per install, with platform and app version.
- Remove tokens the provider reports as unregistered.
- Associate a token with the user only while that user is signed in on that install.
- Remove the association on sign-out, so the next user of the phone does not get the previous user's messages. This is a real privacy incident in field devices that are shared.

Token rotation is normal. Handle the "token changed" event by updating the server before you need it.

## The payload is a contract

Keep the payload small and stable. Most of it should be a reference, not data:

```json
{
  "to": "ExponentPushToken[...]",
  "title": "Job #4412 reassigned",
  "body": "Now assigned to you. Tap to open.",
  "data": { "type": "job", "id": "j_4412", "v": 1 },
  "channelId": "jobs",
  "collapseId": "job-j_4412"
}
```

Rules:

- `type` and `id` route the tap. Unknown `type` goes to a safe screen, never a crash.
- `v` lets you change the payload shape without breaking old clients.
- `collapseId` replaces an older notification about the same record instead of stacking five of them.
- The display text is rendered by the server, so a copy change does not need a release.
- Never put secrets or full personal records in the payload; it is displayed on a locked screen.

Some payloads need to be encrypted or omitted from the lock screen preview. Let the user choose "show previews" in settings and honour it.

## Android channels are a product decision

Android groups notifications into channels, each with its own importance and sound. Once created, a channel's importance is set by the user and cannot be raised by the app.

- Define channels at first launch: `jobs` (default importance), `alerts` (high), `sync` (low, silent).
- Use high importance only for things that must interrupt. Overuse leads users to mute the app entirely.
- Never change a channel's id to "reset" its settings; that creates duplicates in the settings screen.
- A missing channel id on Android 8+ means the notification may be silently dropped. Lab 3 covers this failure.

## Handling the tap

Three entry states, each different:

- **Foreground:** the app is running. Do not navigate immediately; show an in-app banner and navigate on tap, or navigate if the product expects it.
- **Background:** the app is suspended. The tap brings it forward; you must handle the response listener and navigate after the router mounts.
- **Cold start:** the app is not running. The tap launches it, and the payload may be available before or after the root mounts. Buffer the payload until the session is restored.

Make the handler idempotent: the same payload can be delivered twice, and a fast double tap can fire twice. Navigate to a screen, not to a stack of two screens.

## What push is not for

- **Not for sync.** Do not use a silent push as your sync trigger and assume it runs. Use it as an optimisation, with a pull on foreground as the guarantee.
- **Not for critical data delivery.** Fetch the record from the API on open; the payload is a pointer.
- **Not a marketing channel the user did not choose.** Permission is consent, but relevance is retention.

## Quiet hours and the human cost

A push at 2 a.m. has a product consequence: the user turns notifications off, and now nothing arrives. Give the user control:

- Per-category toggles mapped to channels.
- A quiet window for non-urgent categories, enforced on the server.
- Grouping: one message per job, not one per field edit.
- A digest for low-priority updates.

Withholding is a feature. The best push system sends fewer, better notifications.

## Measuring what you can

You cannot measure delivery, but you can measure:

- Sends requested, and sends accepted by the provider.
- Tokens invalidated per week (a sign of stale installs).
- Notification opens (attributed via a link or a deep-link parameter).
- Time from event to open, as a proxy for the chain's health.
- Opt-out rate per category, which tells you what is noise.

These numbers belong on the same dashboard as crashes, because a broken token pipeline looks like a silent product.

:::practice "Route every tap"
1. Define three payload types and one safe fallback.
2. Add channels for jobs, alerts, and sync, with low importance for sync.
3. Handle foreground, background, and cold start, buffering until the session is known.
4. Test a tap while signed out; confirm it lands after sign-in.
5. Send the same notification twice and confirm one screen, not two.
:::

:::resources
WATCH | Push notifications — permissions, tokens, payloads, and taps (search: expo notifications push tokens android channels tutorial) | https://www.youtube.com/results?search_query=expo+notifications+push+tokens+android+channels+tutorial | list the three tap states
READ | Expo documentation, "Push notifications" and "Notification channels" | — | check your payload routing
:::

:::checklist
- Permission is read, never assumed, with an in-app fallback when denied.
- Tokens are stored per install and unlinked on sign-out.
- Payloads carry a type, an id, and a version, and never secrets.
- Android channels are defined once, with honest importance.
- All three tap states route safely and idempotently.
