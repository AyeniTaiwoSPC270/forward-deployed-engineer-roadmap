# Permissions and refusal

> A permission prompt is a negotiation with a user who is busy. Ask at the wrong time and the answer is no forever, because the operating system only lets you ask a limited number of times.

## The rules of the platform

Both platforms impose constraints that change the design:

- **iOS** shows a system prompt once per permission per install. After a denial, the app cannot prompt again; it can only send the user to Settings.
- **Android** allows repeated requests, but a second denial is treated as "don't ask again" on many versions. The app must cope with a permanent no.
- **Provisional** notification permission on iOS delivers quietly without a prompt, which is a good way to earn the full permission later.
- **Scoped access**: photos can be "selected only", location can be "approximate", camera can be limited by device policy.

So the design rule is: never spend a prompt until the user understands why it helps them right now.

## Ask in context, with a reason

The bad pattern is a screen of prompts at first launch. The user has no reason to say yes and denies everything.

The good pattern is a pre-prompt: explain the benefit in one sentence at the moment of use, then trigger the system prompt only if the user agrees.

```text
[ Take a photo of the meter ]
To attach a photo, the app needs camera access.
[ Continue ]   [ Not now ]
```

"Continue" triggers the OS prompt. "Not now" leaves the task usable another way, and the app remembers not to ask again this session.

## What to do when the answer is no

Refusal is a normal state, not an error. Each permission needs a fallback:

| Permission | If denied |
|---|---|
| Camera | pick an existing photo, or enter the value by hand |
| Photos (read) | allow upload from files, or skip the image |
| Location | manual site selection, or last known site |
| Notifications | in-app unread list and a badge |
| Microphone | text note instead of voice |
| Bluetooth | manual device entry, with a retry later |

The fallback must complete the primary task, slower but complete. An app that stops working when a permission is refused is a support cost for the life of the product.

## Just-in-time for the field engineer

A field user's context differs from an office user's. Practical sequencing:

1. On first job open, ask for location, because the app can say "you are at Site 204".
2. Ask for camera when they first tap "add photo", not before.
3. Ask for notifications after the first assigned job, so the value is concrete.
4. Never ask for contacts, and do not ask for background location unless the product genuinely tracks travel.

Background location deserves special caution: iOS requires a clear justification in review, and users are suspicious, correctly. If you need it, explain the exact benefit and provide a visible indicator while it runs.

## Settings, deep links, and recovery

When permission is permanently denied, the only path is Settings. Give a direct route:

```ts
import { Linking } from 'react-native';
if (!granted && !canAskAgain) {
  // show a line of text and a button
  Linking.openSettings();
}
```

Also recheck on foreground: users often grant permission in Settings and return, and the app should notice without a restart. Cache the last known state, refresh it when the app becomes active, and update the UI.

## Privacy manifests and store declarations

Both stores require declarations of what you collect and why:

- **iOS:** a privacy manifest (`PrivacyInfo.xcprivacy`) listing required-reason APIs and data types, plus App Store privacy answers.
- **Android:** a data safety form, and permission declarations in the manifest.

The declarations must match the code. A mismatch discovered in review delays a release; a mismatch missed can remove the app. Keep a one-page data inventory: what is collected, where it is stored, how long, and who it is shared with. The inventory is also the answer to the client's security questionnaire.

## Permission text is product copy

The strings shown in the system prompt are the last chance to earn trust:

- Say what the app does with the permission, in the user's words.
- Name the feature, not the technology. "to attach a photo to the inspection" beats "to access the camera".
- Keep under the platform's practical length; long strings get truncated.
- Localise them; a prompt in the wrong language is a denial.

Review these strings as copy, with the client, before submission.

## A permission test matrix

Test every combination that matters, on both platforms:

| Case | Expected |
|---|---|
| First ask, granted | feature works, no extra prompt |
| First ask, denied | fallback offered, no crash |
| Denied, then open settings, grant, return | feature works without restart |
| Denied permanently | instruction and settings link shown |
| Limited photos (iOS) | selection limited, with a "manage" path |
| Approximate location only | app works at coarser precision |
| Permission revoked while running | graceful degradation, no crash |

This matrix is small and it catches the majority of permission bugs found in the field.

:::practice "Break your own permissions"
1. Deny the camera and confirm the form can still be submitted.
2. Deny notifications and confirm the app shows an unread state.
3. Grant permission in Settings, return to the app, and confirm no restart is needed.
4. Add a pre-prompt with a one-sentence reason before the system dialog.
5. Write the seven-row matrix above for your own app and run it.
:::

:::resources
WATCH | Permissions — prompts, refusal, and recovery on both platforms (search: react native permissions camera notifications best practices) | https://www.youtube.com/results?search_query=react+native+permissions+camera+notifications+best+practices | list the fallbacks for three permissions
READ | Expo documentation, "Permissions" | — | check `canAskAgain` handling
:::

:::checklist
- No permission is requested without a one-sentence reason shown first.
- Every permission has a fallback that completes the primary task.
- Permanently denied states route to Settings and recheck on foreground.
- Store privacy declarations match the code and the data inventory.
- The permission matrix is run on both platforms before release.
