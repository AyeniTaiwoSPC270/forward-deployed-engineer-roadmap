# Field data, low-end devices, and the rig that tells the truth

> Your laptop is the fastest device your product will ever run on, on the best network it will ever see. Every performance decision made there is a decision made for the wrong user.

## The device gap

A representative comparison:

| | Developer laptop | Mid-range Android (2021) |
|---|---|---|
| CPU | 8–16 fast cores | 8 small cores, ~4× slower single-thread |
| Memory | 16–32 GB | 3–4 GB, shared with the OS |
| Network | Office fibre / café Wi-Fi | 4G, variable, 60–150 ms latency |
| Cache | warm, always | cold on first visit, evicted under pressure |

The practical consequence: **a page that takes 900 ms locally measures 3.5–5 s on the phone in the user's hand.** A 300 ms interaction locally is 1.2 s there. The gap is not a small correction; it is the difference between a usable product and an abandoned one.

Chrome DevTools' 4× CPU throttle and "Slow 4G" approximates this, and it is a reasonable default. It is an approximation: throttle only the CPU you are on, and the result depends on your machine. That is why the same profile must be used for every comparison, and why field data remains the arbiter.

## Getting field data without a vendor

You do not need a product to start. Two options, both cheap:

**The web-vitals library plus an endpoint**, as shown in the earlier chapter: LCP, INP, CLS, with route, device class, and connection type. Even 1% sampling gives useful p75 numbers on a site with real traffic.

**Server-side timing**, for TTFB and render time, from the access log: request start, upstream time, response bytes. This catches backend regressions and it exists whether or not the client has analytics.

The minimum viable dashboard: p75 LCP/INP/CLS per route per device class, weekly. A spreadsheet is sufficient. The value is in the segmentation and the trend, not the tool.

## Reading field data without fooling yourself

Four traps:

**Aggregating across routes.** A fast homepage hides a slow checkout. Always segment by route.

**Averages.** Report p75 and p95. The mean is dragged by fast desktop users and describes nobody.

**Sampling bias.** Users who never load the page (because it timed out) do not report a metric. Very slow experiences are under-represented, which means your numbers are optimistic.

**Bot and synthetic traffic.** Filter known bots; they skew fast.

And one interpretive rule: a metric is a symptom, not a cause. LCP of 4 s could be a slow server, a late hero image, or a blocked render. Field data tells you where to look; the trace tells you what to fix.

## The physical rig

What to have on a desk, in order of value:

1. **One genuinely low-end Android phone** (a 2019–2021 budget model, used, cheap). Test on it weekly, on a real network, not office Wi-Fi. This single device finds more real problems than any tooling.
2. **Network throttling that matches the client's users** — if the client's field staff use 3G, throttle to 3G.
3. **A screen reader** installed and configured (VoiceOver on macOS, NVDA on Windows, TalkBack on the phone).
4. **A keyboard** that is not the laptop's, so you unplug habitually.
5. **A device lab service** (BrowserStack, Sauce Labs) for the long tail: old iOS, unusual Android skins, tablets.

The rule for the low-end phone: if a task is not comfortable to complete on it while walking, the product is not done for the client's field staff.

## Testing under real conditions

Three conditions that reveal defects no desktop test finds:

**Cold cache on a slow network.** Disable cache, throttle, reload. Most products have never been tested this way after their first week.

**Backgrounded and resumed.** Mobile browsers evict tabs. Does the app restore state, or does it reload and lose the form?

**Interrupted network.** Toggle airplane mode mid-request. Does the interface show an error, or spin forever? Does the retry duplicate the operation?

The third is where mobile and web converge with the offline-first chapter in the next course: a product that assumes a reliable network is a product that fails in a lift, a basement, or a client's server room.

## Accessibility on a small screen

The intersection of the two halves of this book, and often neglected:

- **Zoom and reflow** at 400% is the same test as a 320px viewport — and it is what a low-vision user does on a phone.
- **Touch target size**: 24×24 CSS px minimum (WCAG 2.5.8), 44×44 recommended. A row of small icon buttons is a motor-impairment defect.
- **Screen reader on Android** (TalkBack) behaves differently from VoiceOver: focus order, announcements for live regions, and form behaviour all vary. Test on the platform the client's users actually have.
- **Reduced motion** matters more on a phone: large parallax on a small screen is the most nauseating combination.

## The report that changes a client's mind

The argument that gets performance funded is a measured comparison in the client's terms:

> On a Samsung A13 over 4G — the median device on your analytics — the order list takes 4.6 seconds to become usable and the search box responds after 1.1 seconds. On a desktop over office Wi-Fi the same page takes 0.9 seconds. Your field staff are on the first profile. Fixing the hero image, the font loading, and the 640 KB bundle would bring the phone case to about 1.8 seconds, based on the same measurement method on a staging build.

Three elements: the specific device that matches their data, the gap between their team's experience and their users', and a number attached to the proposed fix. Without the third, it reads as a complaint.

## The ongoing habit

Performance and accessibility both decay because they are properties of the whole, not of the last change. Two habits keep them:

**Test on the real device, weekly.** One task, on the low-end phone, with the keyboard and the screen reader alternating. Fifteen minutes.

**Read the field data, weekly.** p75 by route, three metrics, look for the change since last week. Five minutes.

Twenty minutes a week, and the product does not drift. The alternative — a big remediation every eighteen months — costs more and is remembered as a failure by the people who paid for it.

:::practice "Build the honest rig"
1. Get access to one low-end Android phone, or borrow a mid-range one and throttle it hard.
2. Install a screen reader on it and enable a keyboard.
3. Complete your product's primary task on it, on a mobile network, cold cache. Time it and write down every friction point.
4. Toggle airplane mode mid-request and note what the interface does.
5. Write the client-facing comparison paragraph with your real numbers.
:::

:::resources
WATCH | Testing performance on low-end devices and field data collection (search: performance low-end Android device testing real user monitoring) | https://www.youtube.com/results?search_query=performance+low-end+android+device+testing+real+user+monitoring | note the device profile the speaker uses
READ | the chapter once more after the video | — | find the cheapest phone you can test on
:::

:::checklist
- Field data is collected, segmented by route and device class, and read weekly.
- p75 and p95 are reported, never averages.
- One genuinely low-end device is tested on a real network every week.
- Cold cache, backgrounded resume, and interrupted network are all tested.
- Touch targets, TalkBack, and 400% reflow are checked on mobile specifically.
