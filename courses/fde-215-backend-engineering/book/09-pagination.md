# Pagination, filtering, and stable reads

> Offset pagination is a lie that works until the table is big and being written to. Cursors are the truth, and they cost one extra sort key.

## Offset, and why it fails

```
GET /tickets?limit=20&offset=40
```

`OFFSET 40` means "skip 40 rows in whatever order the database returns". Two problems:

1. **Cost.** The database still walks the 40 skipped rows. At offset 100 000 the query is slow no matter how good the index.
2. **Instability.** Insert a row at the top between page 2 and page 3, and page 3 starts one row earlier — you show a duplicate. Delete one, and you skip a row entirely. Users notice both, and both are unfixable client-side.

Offset pagination is fine for admin tables over small, mostly static data, and for "jump to page 7" UIs. Everywhere else, use a cursor.

## Cursor pagination

A cursor encodes *where you were*, not *how many you have seen*:

```
GET /tickets?limit=20&after=eyJpZCI6MTIzLCJjcmVhdGVkX2F0IjoiLi4uIn0
```

```python
@dataclass
class Cursor:
    created_at: datetime
    id: int

def encode(c: Cursor) -> str:
    raw = json.dumps({"t": c.created_at.isoformat(), "i": c.id},
                     separators=(",", ":")).encode()
    return base64.urlsafe_b64encode(raw).decode().rstrip("=")

def decode(s: str) -> Cursor:
    padded = s + "=" * (-len(s) % 4)
    data = json.loads(base64.urlsafe_b64decode(padded))
    return Cursor(datetime.fromisoformat(data["t"]), int(data["i"]))
```

and the query becomes a keyset scan:

```sql
SELECT * FROM tickets
WHERE (created_at, id) < (:t, :i)
ORDER BY created_at DESC, id DESC
LIMIT :limit + 1;
```

`limit + 1` is the trick: fetch one extra row, and if it exists you know there is a next page without a `COUNT(*)`. The `id` in the sort key is what breaks ties — without it, rows with the same timestamp can be skipped or repeated, and the cursor is not total.

:::box warn "The cursor must be opaque and validated"
Base64 is not encryption: a client can read and edit it. That is fine — a forged cursor can only produce a wrong page, not access. But you must **validate** it: bad base64, missing keys, a non-ISO timestamp → `400`/`422`, never a `500` and never a silent fallback to page 1.
:::

## The response shape

```json
{
  "items": [ ... ],
  "next": "eyJ0Ijoi...",
  "prev": null,
  "has_more": true
}
```

Decisions that must be consistent across the whole API:

- `next` is `null` on the last page, never absent (clients should not need `has_more` *and* `next`; pick `next` as the source of truth and keep `has_more` for display).
- `prev` requires the same keyset logic in reverse (`>` with `ORDER BY` flipped), then reverse the rows. Many APIs skip `prev` entirely, which is honest and simpler.
- Total counts are a separate, optional endpoint. Counting on every page is the single most common cause of a slow list endpoint.

## Filters must be part of the contract

```
GET /tickets?status=open&status=blocked&assignee=7&created_after=2027-01-01
```

- Unknown query parameters: ignore or reject? Reject (`422`) if your client is your own front end — it catches typos. Ignore on a public API where clients add tracking params.
- Repeated keys mean OR within a field, AND across fields. Say so in the docs, and test it.
- `created_after` is a date, not a datetime — decide whether it is inclusive (`>=`) and write it down. Half of all "off by one day" bugs are this.
- Filtering on a non-indexed column is an outage waiting for scale. Every filter you expose needs an index that supports it in the same order as the sort.

## Stable reads under writes

A list endpoint paginated by cursor gives a *consistent snapshot* only if the sort key never changes. Sorting by `updated_at` breaks: editing a row moves it, so a client paging through can miss it or see it twice. Sort by `created_at, id` — immutable — and let clients filter on `updated_after` to poll for changes.

The same rule applies to exports: a report that pages over mutable data is wrong, and the correct fix is a snapshot (a temporary table, or a consistent read transaction).

:::practice "Prove the offset bug"
Insert 30 rows. Fetch `limit=10&offset=10`. Insert one row at the top. Fetch `limit=10&offset=20`. Note which row you never saw. Then repeat with a cursor and note that the answer is stable. This ten-minute experiment is the argument you will need in a design review.
:::

:::resources
WATCH | Pagination, filtering, and stable reads — lecture (search: backend engineering api) | https://www.youtube.com/results?search_query=backend+engineering+api+pagination+filtering+stable+reads | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- List endpoints use a keyset cursor with a unique tie-breaker.
- A forged cursor is `422`, not `500` and not a silent page 1.
- `next` is `null` on the last page.
- Every exposed filter has a supporting index in sort order.
:::

:::newpage
:::
