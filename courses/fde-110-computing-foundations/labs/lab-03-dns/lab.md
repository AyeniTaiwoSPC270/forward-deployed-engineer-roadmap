# Lab 3 — Audit a DNS zone

**Time:** 4 hours · **Weight:** 20% of the lab mark · **Due:** Saturday of week 6

## Goal

Write `dnscheck.py`, a linter for a simplified DNS zone file. It reports the four mistakes that
take sites down in practice: a CNAME loop, a CNAME at the apex, a CNAME sharing a name with other
records, and a mail or name-server target that does not exist.

DNS is where "it works on my machine" and "it works for everyone else" diverge. A zone file is
data, so it can be checked by a program — and it should be, on every change.

## Zone file format

One record per line: `<name> <TTL> <class> <type> <value>`. Comments start with `;` or `#`.
Blank lines are ignored. `@` means the zone's own name (from `$ORIGIN`). Names without a trailing
dot are relative to `$ORIGIN`; names with a trailing dot are absolute.

```
$ORIGIN example.com.
@        3600 IN SOA  ns1.example.com. admin.example.com.
@        3600 IN NS   ns1.example.com.
@        3600 IN A    192.0.2.10
www      300  IN CNAME example.com.
mail     300  IN A    192.0.2.20
@        300  IN MX   10 mail.example.com.
api      300  IN CNAME www.example.com.
```

Supported types: `A`, `AAAA`, `CNAME`, `MX`, `NS`, `TXT`, `SOA`. Anything else is an issue of kind
`unknown_type` (not a parse failure).

## Required interface

```bash
python dnscheck.py <zonefile>
```

Output: one JSON object on stdout.

```json
{
  "records": 8,
  "ok": false,
  "issues": [
    {"line": 7, "name": "www.example.com", "kind": "cname_at_apex", "detail": "CNAME at the zone apex is not allowed"}
  ]
}
```

`issues` is sorted by `line` ascending, then `kind`. Line numbers are 1-based and refer to the
input file. Exit code **0** when `issues` is empty, **1** when there are issues, **66** if the
file is missing, **64** if the argument is missing.

### Issue kinds

| Kind | Meaning |
|---|---|
| `cname_at_apex` | a `CNAME` whose owner name equals the zone origin |
| `cname_conflict` | a name has a `CNAME` **and** any other record type (including another `CNAME` with a different value) |
| `cname_loop` | following CNAMEs from this name returns to a name already visited |
| `missing_target` | an `MX` or `NS` target has no `A`, `AAAA` or `CNAME` record in the zone |
| `bad_a` | an `A` value is not a dotted-quad IPv4 address |
| `duplicate` | an identical record appears more than once (report on the later line) |
| `unknown_type` | a type outside the supported list |
| `no_ns` | the zone has no `NS` record at the apex |

Report a loop once per name that participates in it. Report one `missing_target` per record, not
per target.

## Example

The zone above produces exactly one `cname_at_apex` (line 4) and one `cname_loop`? No — `www`
points at the apex, and the apex has an `A`, so that chain terminates. The output is the single
issue shown.

## Acceptance criteria

1. Every record parses, including relative names, `@`, and trailing-dot absolute names.
2. Name comparison is case-insensitive and ignores a trailing dot.
3. All eight issue kinds are detected, with correct line numbers.
4. Issues sorted by line, then kind.
5. Exit codes as specified; stdout is valid JSON in every non-usage case.
6. A duplicate is reported once, on the later occurrence.

## How it is marked

| Criterion | Points |
|---|---|
| Parsing: comments, `$ORIGIN`, `@`, relative names | 25 |
| CNAME loop and conflict detection | 25 |
| `missing_target` and `no_ns` | 20 |
| `bad_a`, `duplicate`, `unknown_type` | 15 |
| Ordering, line numbers, exit codes | 15 |

Pass mark 70. Tests: `python -m pytest tests/ -v`.

## Hint ladder

1. **Normalise every name to absolute and lowercase on the way in.** Keep two maps: `owners`
   (name → list of records) and `targets`.
2. **Parse right-to-left.** `parts = line.split()`, then `type = parts[3]`, `value = " ".join(parts[4:])`.
   A `TXT` value may contain spaces; joining the rest handles it.
3. **A loop is a walk, not a graph algorithm.** Follow the CNAME chain at most `len(records)`
   times; if you revisit a name, it is a loop. Start a fresh walk from each name so each
   participant gets reported.
4. **`www` means `www.example.com.`** — append the origin unless the name already ends in `.`
   or is `@`.
5. **`missing_target` only applies to `MX` and `NS`.** MX values have a preference number first;
   the target is the last field.
6. **Do not report `cname_conflict` twice for the same name**, once per record. Deduplicate.

## The professional detail

This is a real tool shape: parse a declarative file, build an index, run invariant checks, emit
machine-readable findings with line numbers sorted deterministically. That is what `terraform
validate`, `nginx -t` and `kubectl --dry-run` all do. Write it once here and you will recognise
the pattern in every platform tool you meet.
