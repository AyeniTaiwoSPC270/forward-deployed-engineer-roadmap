# Offline UX: states, honesty, and trust

> Users forgive a slow app. They do not forgive an app that says "saved" when it is not, or one that shows yesterday's data as if it were today's.

## The four states every screen has

Every screen that shows synced data has four states, and all four need a design:

1. **Fresh**: data from the server, recent.
2. **Stale**: local data, last sync older than the threshold.
3. **Pending**: local changes not yet confirmed.
4. **Failed**: a write or sync failed and needs attention.

Most apps design only the first and let the rest appear as accidental empty screens. The fix is a small, consistent set of components used everywhere.

## Saying what is true

The default mistake is a global spinner. It hides whether there is no data, old data, or a failed request.

Better messages, from a real field app:

- "Showing data from 08:12. Tap to refresh."
- "3 changes waiting to send."
- "1 change could not be sent. Tap for details."
- "You are offline. New inspections will send when you reconnect."
- "This section needs a connection."

Each sentence is short, specific, and actionable. None of them is a spinner.

## Pending is a first-class visual

A row that has not been confirmed by the server should look slightly different: a clock icon, a muted opacity, a badge. Not enough to look broken, enough to be honest.

Rules:

- Do not block the user while a write is pending; let them continue.
- Do not let them edit a row that is mid-flight in a way that creates two conflicting edits; either queue an update or wait a moment.
- Let them see the queue and retry a failed item.
- Never delete a pending row from the UI because the server has not confirmed it yet.

The worst pattern is "optimistic success with hidden failure": the row appears saved, the sync fails silently, and the user finds out a week later when payroll does not match.

## Onboarding to offline

Users do not know what works offline. Tell them, once, at the point it matters:

- A one-time card: "This app works offline. Your inspections are saved on this phone and sent when you have signal."
- A small offline indicator in the header, only when offline, not a red banner screaming.
- A visible count of unsent items on the home screen.

The offline state should reduce anxiety, not increase it. The user's mental model should be "my work is on the phone", because it is.

## Empty states that help

An empty list offline is ambiguous: no records, or not synced yet? Distinguish:

- "No jobs assigned today" when the sync succeeded and the list is genuinely empty.
- "No data yet. Connect once to download today's jobs." when nothing has synced.
- "Showing 12 of 40 jobs; the rest need a connection." when partial.

Empty states are where a lot of trust is built or lost, and they are usually the last thing designed.

## Errors with a next step

An error message should say what happened and what the user can do:

- "Could not send. We will retry automatically."
- "Could not send: the job was reassigned. Your note is saved on this phone."
- "Photo upload failed. Check storage space and try again."

Avoid: "Something went wrong", "Network error", and any message that offers only "OK".

## Latency and perceived speed

Offline-first makes the app feel fast, which is a competitive advantage in field work. Protect that:

- Paint from local data before any network call.
- Show skeleton rows only on a genuine first load, and only briefly.
- Use optimistic updates for the user's own actions.
- Keep the interaction under 100 ms for a tap response, even if the work continues.
- Never animate a loading spinner for a state you already have data for.

## The trust contract

Write it down and show it to the client:

1. Work is saved on the device the moment the user taps save.
2. It is sent automatically when a connection is available.
3. If it cannot be sent, the user is told, with the reason.
4. Nothing is deleted before the server confirms it.
5. The app never shows old data without saying how old it is.

These five lines are the difference between an app a field team trusts and one they work around with paper.

:::practice "Design the four states"
1. Take one list screen and build fresh, stale, pending, and failed states.
2. Add a last-sync timestamp that updates after each pass.
3. Add a pending badge and a failed-items panel with retry.
4. Write the three empty-state messages for that screen.
5. Ask someone to use it in airplane mode for two minutes and watch where they hesitate.
:::

:::resources
WATCH | Offline UX — stale data, pending writes, and honest errors (search: offline first ux design patterns pending state sync) | https://www.youtube.com/results?search_query=offline+first+ux+design+patterns+pending+state+sync | write the five trust lines
READ | the chapter's empty-state examples once more after the video | — | rewrite your worst message
:::

:::checklist
- Every synced screen has fresh, stale, pending, and failed states designed.
- The last sync time is visible and accurate.
- Pending writes look pending, and failures are never hidden.
- Empty states distinguish "no data" from "not synced".
- The five-line trust contract is written and tested in airplane mode.
