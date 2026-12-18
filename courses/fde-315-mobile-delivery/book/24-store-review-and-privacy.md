# Store review, privacy, and permission text

> The store is not a passive host. It is a reviewer with a rulebook, and the rulebook is part of your delivery plan whether you read it or not.

## The review is a test you can prepare for

Most rejections come from a small set of causes, and almost all of them are cheap to prevent:

1. A missing or broken demo account, so the reviewer cannot get past sign-in.
2. Incomplete metadata: description, screenshots, support URL, privacy policy.
3. Permission strings that do not say what the app does with the data.
4. A feature that requires a physical device the reviewer does not have (no explanation).
5. Broken links, placeholder content, or a crash on an empty account.
6. Sign in with Apple missing when another third-party sign-in exists (iOS rule).
7. Account deletion missing when the app creates accounts.

Write the checklist once, use it every submission, and keep the demo account working. A stale demo password costs a day each cycle.

## What the reviewer sees

The reviewer installs the build from the store and tries the app as a new user. Plan for that path:

- Create a demo account with realistic data, and put the credentials in the review notes.
- Make the app work on an empty account, with helpful empty states.
- Do not hide core functionality behind a server-side flag that is off in production.
- Provide a short review note explaining anything non-obvious: a Bluetooth device, a site-specific flow, a login code.

A two-paragraph note in the review field has saved more releases than any code change.

## Privacy declarations must be true

Both stores ask what you collect. The answers are legally meaningful and are checked against the app's behaviour.

- **Data types**: identifiers, contact info, location, photos, health, usage, diagnostics.
- **Purpose**: app functionality, analytics, advertising, personalisation.
- **Linked to the user** or not; used for tracking or not.
- **Third-party SDKs** included, because they collect too. A crash reporter and an analytics tool both count.

Keep a one-page inventory: data type, where it goes, retention, vendor. Update it when a dependency changes, not when a rejection arrives.

The client's legal team will ask for this, and so will a public-sector procurement questionnaire. Build it once.

## Permission text as copy

The system prompt string is the last chance to explain. Each one should name the feature and the benefit:

- "Allow camera access to photograph the equipment you are inspecting."
- "Allow location access to record where each inspection took place."
- "Allow notifications to alert you when a job is assigned to you."

Avoid "This app needs access to your camera." It explains nothing and reads as a demand.

On iOS, usage description strings are in `app.json` and are reviewed. A vague string is a rejection; a missing one is a crash.

## Privacy policy for a client app

The policy must be specific enough to be credible:

- What is collected, in plain language.
- Why, and for how long.
- Who it is shared with (the client's systems, sub-processors).
- How a user requests deletion and how long it takes.
- Contact details that work.

Host it at a stable URL that does not require a login. Reviewers open it, and so does the client's procurement.

## Data retention and deletion

Two requirements that are easy to miss:

- **Account deletion in the app** where the app creates accounts. A web form is not always accepted; the requirement usually asks for in-app initiation.
- **Local data deletion** on sign-out, at least for shared devices, and a visible "clear local data" action for the user.

A field device shared across a shift change is a realistic scenario. Local data from the previous user must not survive the sign-out.

## The submission checklist

- [ ] Version and build number incremented.
- [ ] Release notes written for users.
- [ ] Demo account valid, credentials in review notes.
- [ ] Screenshots match the current UI on both device classes.
- [ ] Privacy policy URL live and reachable without login.
- [ ] Privacy declarations updated for any new SDK.
- [ ] Permission strings reviewed for clarity.
- [ ] Account deletion path tested.
- [ ] Tested on a physical device from the store build, not just the preview.
- [ ] Rollout plan and halt thresholds agreed.

Ten items, ten minutes, and it removes most of the variance from a release.

## When a review goes wrong

Rejections happen. Handle them as a process:

- Read the exact guideline cited; do not argue with the reviewer's interpretation in general.
- Fix, or explain with a concrete demonstration (a video, a test account, a document).
- Reply in the resolution centre with evidence, once, politely.
- If a rejection is unfair, escalate; do not resubmit unchanged three times.

Keep a log of rejections and causes. Patterns become process fixes.

:::practice "Prepare a submission"
1. Write the ten-item checklist for your app and fill it in.
2. Create a demo account with realistic data and verify it works from a clean install.
3. Rewrite three permission strings to name the feature and the benefit.
4. Write a one-page data inventory with vendors and retention.
5. Test the account deletion path end to end.
:::

:::resources
WATCH | Store review and privacy — declarations, permission text, and rejection causes (search: app store review guidelines privacy manifest rejection reasons) | https://www.youtube.com/results?search_query=app+store+review+guidelines+privacy+manifest+rejection+reasons | list the seven common rejections
READ | Apple App Store Review Guidelines, sections 5.1 and 4.2 | — | check your metadata
:::

:::checklist
- A submission checklist is run every release, with a demo account.
- Privacy declarations match the code and every third-party SDK.
- Permission strings name the feature and the benefit.
- The privacy policy is specific, public, and current.
- Account and local data deletion are implemented and tested.
