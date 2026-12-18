# TCP, TLS, and what "secure" means

> TCP makes an unreliable network look like a reliable pipe. TLS makes that pipe private and proves who is on the other end. Both are handshakes before they are anything else, and the handshake is where the delay lives.

If you have ever stared at a browser spinner wondering whether the problem was the server, the network or the certificate, this chapter is the answer. It is also the chapter that makes `curl -v` readable, which turns every future network problem into a sequence of named steps.

## The three-way handshake

Before any data moves, TCP establishes state on both ends:

```
client                          server
  |  ---- SYN (seq=x) --------->  |   "I would like to talk, my sequence starts at x"
  |  <--- SYN-ACK (seq=y,ack=x+1) |   "Fine, mine starts at y, I heard x"
  |  ---- ACK (ack=y+1) -------->  |   "Acknowledged"
  |  ---- data ----------------->  |
```

Three messages, one round trip. On a 150 ms connection, that is 150 ms before the first byte of the request is even sent. Add TLS (two more round trips in older versions, one in TLS 1.3), then HTTP, then the response — and a page that "takes a second" has spent most of it shaking hands.

This is why:

- **Connection reuse matters.** HTTP keep-alive and connection pools exist to avoid paying the handshake repeatedly.
- **CDNs are fast.** They terminate TCP near the user, so the handshake is 10 ms instead of 150 ms.
- **A single slow request can be a DNS problem, a TCP problem or a server problem**, and you cannot tell without looking at the timing of each step.

## What TCP guarantees, and what it costs

TCP promises ordered, reliable delivery of a byte stream. It delivers that promise with sequence numbers, acknowledgements, retransmission timers, and **flow control** (a window that says how much the receiver can buffer) plus **congestion control** (slowing down when packets are lost).

The cost is **head-of-line blocking**: if packet 5 is lost, packets 6–10 are buffered and cannot be delivered to the application until 5 is retransmitted. One lost packet stalls the whole stream. On a lossy link — hotel Wi-Fi, mobile data in a basement — this is why an SSH session freezes rather than degrades.

| | TCP | UDP |
|---|---|---|
| Connection | yes, handshake | none |
| Ordering | guaranteed | none |
| Loss handling | retransmits | dropped |
| Head-of-line blocking | yes | no |
| Used by | HTTP/1.1, HTTP/2, SSH, Postgres | DNS, video, games, HTTP/3 (QUIC) |

HTTP/3 runs over QUIC, which is UDP-based and solves head-of-line blocking at the stream level. You do not need to implement it; you need to recognise `h3` in a `curl` output and know why it exists.

## TLS: what the padlock actually means

TLS does three things, and the padlock in the browser represents all three:

1. **Confidentiality** — the traffic is encrypted, so the Wi-Fi owner cannot read your password.
2. **Integrity** — tampering is detected, so the page you receive is the page the server sent.
3. **Authentication** — the server proves it controls the private key for a certificate that a trusted authority issued for that name.

The handshake (TLS 1.3, simplified):

```
client                                    server
  | --- ClientHello (versions, ciphers, SNI) --> |
  | <-- ServerHello, Certificate, Finished ----- |
  | --- Finished, then encrypted application data |
```

The **SNI** (server name indication) is how one IP address serves many sites: the client says which name it wants before encryption starts, and the server picks the certificate. It is also why, for years, an observer could tell which site you visited even over HTTPS.

The **certificate** is a signed statement: "this public key belongs to `example.com`, signed by Let's Encrypt". Your operating system and browser ship with a list of trusted authorities. A certificate is trusted if the chain of signatures reaches one of them, the name matches, and the dates are valid.

```bash
$ openssl s_client -connect example.com:443 -servername example.com </dev/null 2>/dev/null \
  | openssl x509 -noout -subject -issuer -dates
subject=CN = example.com
issuer=C = US, O = Let's Encrypt, CN = R3
notBefore=Nov  1 00:00:00 2026 GMT
notAfter=Jan 30 23:59:59 2027 GMT
```

That single command answers "is the certificate the problem" in five lines.

## The five certificate failures

| Error | What it means | Who caused it |
|---|---|---|
| `certificate has expired` | `notAfter` is in the past | automation that failed to renew |
| `hostname mismatch` | certificate is for `www`, you asked for the bare domain | DNS or config |
| `unable to get local issuer certificate` | intermediate certificate not sent | server misconfiguration |
| `self signed certificate` | not issued by a trusted authority | internal service, or an attack |
| `certificate verify failed` on API calls only | client trust store lacks the corporate root | corporate proxy |

The last one deserves emphasis because it is the most common false alarm in enterprise work: the browser trusts the company's interception proxy because the proxy's root was installed in Windows' trust store; Python's `requests` uses its own bundle (`certifi`) and does not. The fix is to point the client at the system store or add the root explicitly — never `verify=False`, which turns off the only thing TLS is for.

:::box red "Never disable verification"
`curl -k`, `verify=False`, `NODE_TLS_REJECT_UNAUTHORIZED=0` all "fix" the error by removing the check that makes HTTPS meaningful. In a temporary local test it is excusable if you write down that you did it. In code, it is a security bug that will survive review because it makes tests pass.
:::

## Reading a TLS connection

A full diagnostic of an HTTPS endpoint, in order:

```bash
# 1. Does the name resolve?
nslookup api.example.com

# 2. Does TCP connect, and how fast?
curl -v -o /dev/null -s -w 'connect=%{time_connect} tls=%{time_appconnect} total=%{time_total}\n' \
  https://api.example.com/health

# 3. Is the certificate valid for this name, from this machine?
openssl s_client -connect api.example.com:443 -servername api.example.com </dev/null 2>/dev/null \
  | openssl x509 -noout -subject -dates

# 4. What does the server actually say?
curl -i https://api.example.com/health
```

The timing line is the most valuable: `time_connect` near `time_appconnect` means TLS was cheap; a gap means the TLS handshake is slow (usually a distant server or a large certificate chain); `time_total` much larger than both means the server itself is slow. That one line distinguishes three different incidents that all look like "the API is slow".

## MTU, VPNs, and the hang that is not a timeout

One more failure belongs here because it wastes days: a connection that establishes, sends a small request, receives a small response, and then hangs forever on a large response. The cause is usually **MTU mismatch** — a VPN or tunnel reduces the maximum packet size, a router in the path drops the oversized packets without telling anyone, and TCP retransmits into the void.

The signature: small requests work, large downloads stall, and `ping -s 1472` (or `-l 1472` on Windows) with the "don't fragment" flag fails at some size. The fix is on the network (clamp the MSS), but the diagnosis is worth knowing because the symptom looks exactly like a slow server, and no amount of application logging will show it.

## What to take into the job

Three habits, all cheap:

- **Time the phases.** `curl -w` with `time_namelookup`, `time_connect`, `time_appconnect`, `time_starttransfer`, `time_total` turns "slow" into a stage. Keep the format string in your notes.
- **Check the certificate dates before blaming the app.** Expiry is the single most common cause of a sudden, total, "nothing changed" outage — because nothing did change; the date arrived.
- **Do not paper over trust errors.** Fix the trust store, send the missing intermediate, or renew the certificate. Every shortcut here is a future incident with your name in the commit.

HTTP comes next: the protocol that runs on top of this pipe, and the place where most application bugs actually live.

:::resources
WATCH | TCP, TLS, and what "secure" means — lecture (search: computer science systems) | https://www.youtube.com/results?search_query=computer+science+systems+tcp+tls+secure+means | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
