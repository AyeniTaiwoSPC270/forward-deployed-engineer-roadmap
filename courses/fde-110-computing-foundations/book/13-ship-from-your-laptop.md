# Ship a page from the laptop you have

> By the end of this chapter you will have a URL that works on someone else's phone. Not a screenshot, not a localhost — a URL. It is the first proof that the whole stack is real, and it takes about an hour.

The previous twelve chapters were the map. This one is the walk. You will serve a page from a 15 MB Python process on your own machine, expose it to the internet, and then put the same page on a free static host so it survives your laptop closing. Both halves matter: the first teaches you the network, the second teaches you deployment.

## What you need

- The laptop you have, with Python 3 installed (`python --version`).
- A browser and a phone with mobile data.
- Nothing else. No server, no card, no account — until part two, which needs a free GitHub account.

## Part one: serve a page from your laptop

Create a folder and one file:

```bash
mkdir -p ~/sites/hello && cd ~/sites/hello
cat > index.html <<'HTML'
<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Hello from the laptop</title>
    <style>
      body { font-family: system-ui, sans-serif; max-width: 40rem; margin: 4rem auto; padding: 0 1rem; }
      code { background: #f2f2f2; padding: .1rem .3rem; }
    </style>
  </head>
  <body>
    <h1>It is served from a laptop</h1>
    <p>This page is being served by <code>python -m http.server</code>, a 15 MB process,
       from a machine with no public IP address.</p>
    <p>Served at <span id="t"></span></p>
    <script>document.getElementById('t').textContent = new Date().toISOString();</script>
  </body>
</html>
HTML
python -m http.server 8000
```

Open `http://localhost:8000` — it works. That is a real HTTP server: it parses the request, maps the path to a file, guesses the content type, and writes a response. It is single-threaded and has no security, which is fine for one hour and wrong for one customer.

Now try from your phone on the same Wi-Fi: `http://192.168.1.42:8000` (your private IP from chapter 6). Three things can happen, and all three are lessons:

1. **It loads.** Your firewall allows it; note that the server bound to `0.0.0.0`, not `127.0.0.1`.
2. **Connection refused.** Something is listening but not on that interface. Kill the server and run `python -m http.server 8000 --bind 0.0.0.0`.
3. **It hangs, then times out.** Windows Firewall is dropping the packets. Allow Python on private networks when prompted (or add a rule), and try again.

Whichever happened, you have now met steps 3, 4 and 6 of the nine-step map in person.

## Part two: a URL that works anywhere

Your laptop has no public address, and your router will not give you one. Two ways out, and you should do both because they teach different things.

### Option A — a tunnel (fastest, temporary)

A tunnel opens an outbound connection from your machine to a relay, and the relay forwards public requests down that connection. No port forwarding, no DNS, works behind any firewall.

```bash
# Cloudflare quick tunnel — no account needed, random URL, dies with the process
$ cloudflared tunnel --url http://localhost:8000
# prints something like: https://random-words-here.trycloudflare.com
```

Alternatives with the same idea: `ngrok http 8000`, `ssh -R 80:localhost:8000 serveo.net`. All free, all temporary, all excellent for demos.

Open the printed URL on your phone with Wi-Fi off. It works. What just happened: your laptop made an outbound TCP connection, the relay accepted inbound HTTPS, terminated TLS with a valid certificate for *its* domain, and forwarded the request over your connection. DNS pointed at the relay; TLS was the relay's; your laptop never had a certificate or a public IP.

That is the same pattern a reverse proxy uses inside a company, and the same pattern a CDN uses. You have now built one.

:::box amber "A tunnel is not a deployment"
A quick tunnel dies when your laptop sleeps, and the URL changes. It is for demos, pairing sessions, and showing a customer a prototype. Never send a tunnel URL to a customer as "the app"; send it with the sentence "this is running on my laptop and will be gone in an hour".
:::

### Option B — a static host (permanent, free)

The same three files can live on a CDN and be served without your laptop:

```bash
cd ~/sites/hello
git init -b main
git add index.html
git commit -m "Add the hello page"
gh repo create hello-page --public --source=. --push   # or create it in the browser
```

Then enable GitHub Pages (Settings → Pages → Deploy from branch → `main` / root) or drag the folder into Netlify Drop. Within a minute you have `https://<user>.github.io/hello-page/`, served from a CDN, with TLS, for free, forever, while your laptop is off.

Compare the two:

| | Tunnel | Static host |
|---|---|---|
| Lives while laptop is on | yes | no |
| Stable URL | no (random) | yes |
| TLS certificate | relay's domain | the host's domain |
| Cost | free | free |
| Teaches | NAT, proxies, TLS termination | build → deploy → CDN |
| Use it for | demos | portfolios, docs, reports |

## Part three: prove it

Two pieces of evidence, and both go in your log:

```bash
# the headers, including the server and cache headers
curl -sI https://<your-url> | sed -n '1,12p'

# the timing, split by phase
curl -s -o /dev/null -w 'dns=%{time_namelookup} connect=%{time_connect} tls=%{time_appconnect} ttfb=%{time_starttransfer} total=%{time_total}\n' \
  https://<your-url>
```

The timing line is the whole of Part Two in one output: DNS, TCP, TLS, server, total. On the static host, `tls` and `ttfb` will be small and the total dominated by the connection — because the file is tiny. On the tunnel, `ttfb` will be larger, because the request travels to the relay, down the tunnel, to your laptop, and back.

Write both lines in your lab log with one sentence: which phase is largest, and why.

## The five failures you will hit

| Symptom | Cause | Fix |
|---|---|---|
| `Address already in use` | something is on port 8000 | `netstat -ano \| grep :8000`, kill it, or pick 8001 |
| Phone cannot connect on Wi-Fi | bound to `127.0.0.1`, or firewall | `--bind 0.0.0.0`, allow the app |
| Tunnel URL gives 502 | your local server is not running | restart `python -m http.server` |
| GitHub Pages shows 404 | wrong branch/folder, or no `index.html` at the root | check Settings → Pages, wait 60 s |
| Page loads but styles are missing | wrong path case (`Style.css` vs `style.css`) | match case exactly; Linux is case-sensitive |

Every one of those is a diagnostic, not an accident. The 404 from Pages is step 7; the 502 from the tunnel is step 7 through a proxy; the missing styles are step 9 with a case-sensitive fetch.

## What this gives you for the job

Three things that transfer directly:

- **You can demo without infrastructure.** A tunnel plus a laptop is how most prototypes are shown, and knowing the limits (temporary, your machine) is part of showing it well.
- **You can read a deployment.** Static host, CDN, reverse proxy, origin — the vocabulary in chapter 12 is now something you have operated, not memorised.
- **You have a URL to put in your LinkedIn post.** "I served this from my laptop, then moved it to a CDN" is a better post than "learned about HTTP", because it contains evidence.

:::practice "Two URLs, one page"
Ship the same `index.html` twice: once through a tunnel, once on a static host. Put both URLs in a text file with the `curl -w` timing for each. Then answer, in two sentences: which is faster, and which would you give a customer? The answer is not the same question, and noticing that is the point.
:::

The last chapter is the one you will use for the rest of your career: a diagnosis order that turns "it's broken" into a stage, a command, and a sentence you can put in a ticket.

:::resources
WATCH | Ship a page from the laptop you have — lecture (search: computer science systems) | https://www.youtube.com/results?search_query=computer+science+systems+ship+page+laptop+have | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
