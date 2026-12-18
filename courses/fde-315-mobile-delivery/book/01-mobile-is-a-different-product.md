# Mobile is a different product

> A mobile app is not a website in a smaller window. It runs on a device you do not control, on a network that disappears, with a release process that takes days and a user who can uninstall in one tap. The constraints are the design.

## The constraints that shape everything

Mount a web app on a phone and it still works, badly, because the browser hides most of the device from you. Package a mobile app and the device arrives in full: the radio drops, the operating system suspends your process, the store gates your release, the battery drains, and the phone in the user's hand is three years old.

These are not edge cases to be handled later. They are the shape of the product:

- **Intermittent connectivity.** The app must open, show useful content, accept writes, and reconcile later. Every screen needs a defined behaviour for "no connection" and "slow connection".
- **Limited and variable hardware.** A mid-range Android phone is the target, not the newest iPhone. Memory, CPU, thermal budget, and battery are constraints you measure against.
- **A release cycle measured in days.** Some code can be updated over the air; native code cannot. Design so that most changes do not need a store build.
- **The OS can kill you.** Background execution is limited and permissions can be revoked at any time. Persist state before you need it, not when you are asked to.
- **The store is a gatekeeper.** Review guidelines, privacy declarations, and permission justifications are part of delivery, not paperwork after it.

A website that loses a connection shows a browser error page. A mobile app that loses a connection must still work. That single difference accounts for most of this course.

## What "native" means now

React Native renders real native components: a `<Text>` becomes a `UILabel` or `TextView`, a `<View>` becomes a `UIView` or `android.view.View`. JavaScript runs on its own thread and crosses into native code through a bridge or, in the new architecture, through a direct interface. The result is close to native for most product surfaces, with escape hatches when it is not.

The failure mode is carrying the web mental model across. There is no DOM, no global CSS cascade, no synchronous local storage worth using, and no browser to absorb your mistakes. Layout is a flexbox subset. There is no `document`. Touch is the only input on most phones, and accessibility works through an accessibility tree you must populate.

The second failure mode is believing a cross-platform app is one codebase. It is one repository with two products that share most of their logic. The differences — back button, permissions, notification channels, store review, keyboard behaviour, safe areas — are where the bugs live.

## Choose the smallest surface

Before you write a line, ask whether the product needs an app at all. A responsive web app avoids the store, the review, and the update lag. It installs to the home screen as a progressive web app, it works with a link, and it ships in minutes.

Build native when at least one of these is true:

- You need push notifications that arrive when the app is closed.
- You need deep offline behaviour with local data that outlives the browser.
- You need the camera, Bluetooth, background location, or the file system in depth.
- The client needs a presence in the app drawer for commercial or brand reasons.
- The interaction is gesture-heavy and the web version feels wrong.

If the answer is "the client asked for an app", write the user problem down first. Half the time a good web app plus a home-screen install solves it, and you have saved the client a store account, two review cycles, and a year of update overhead.

## The delivery promise

Whatever the stack, the promise to the user is the same and it is testable:

1. The app opens in under three seconds on a mid-range phone.
2. It shows useful content without a network.
3. It completes the primary task offline where the task allows it.
4. It syncs without creating duplicates or losing edits.
5. It survives being killed mid-task without losing input.
6. It can be updated without the user losing data.
7. It can be handed to someone else and still be built and shipped.

Every technique in this book serves one of those seven lines. When a decision is unclear, ask which promise it protects.

## The economics of getting it wrong

Mobile mistakes are expensive because they are slow to correct. A web bug ships in an hour. A mobile bug ships in a day if it is JavaScript and can go over the air, or in a week if it is native and needs review, or in two weeks if the store rejects it.

That asymmetry changes how you work:

- Test on real devices before release, not after a report.
- Keep the native surface small so that most fixes are JavaScript.
- Treat the offline path as a first-class path, because it is the one you cannot debug remotely.
- Put a kill switch or a version gate in the app from day one, so you can stop a bad release without a store build.

The rest of this book is the mechanics of keeping the promise. It starts with the platform you will build on.

:::practice "Take an app offline"
1. Choose an app you use daily. Put the phone in airplane mode.
2. Complete its primary task. Note exactly where it fails, what it shows, and whether it keeps your input.
3. Put the network back and note whether anything was lost or duplicated.
4. Write the seven promises from this chapter and mark each one pass or fail for that app.
5. Keep the list. It is the requirement list for your own build in the labs.
:::

:::resources
WATCH | Mobile is a different product — constraints, native meaning, and choosing a surface (search: react native mobile app constraints offline first introduction) | https://www.youtube.com/results?search_query=react+native+mobile+app+constraints+offline+first+introduction | write the seven promises from memory afterwards
READ | React Native documentation, "Core Components and APIs" | — | note what has no web equivalent
:::

:::checklist
- The seven delivery promises are written down and each is testable.
- The team has decided, in writing, why this product is an app and not a web page.
- Offline behaviour is defined for the main screens before build starts.
- The target device class is named, including an old Android phone.
- A version gate or kill switch is planned from the first release.
