# Caching media and files

> Photos and documents are the bulk of a mobile app's data. Get the cache wrong and the client pays for bandwidth twice, the app runs out of disk, and the gallery shows blank squares in the places that matter.

## The three sizes of every image

An image on the phone exists in at least three forms: the camera original, the upload, and the display variant. Confusing them is why apps upload 4 MB JPEGs to show a 90 px avatar.

- **Capture:** 12 MP, 3–5 MB. Keep only if the product needs full resolution; otherwise discard after processing.
- **Upload:** resize to the largest use (a document scan might need 2000 px), compress to JPEG quality 0.8, strip EXIF location unless the product wants it.
- **Display:** request a variant sized to the display and density. A 360 px thumbnail at 3× DPR is 1080 px, not 4000.

A forward deployed engineer should be able to state the bytes: "a photo capture is about 850 KB on disk and 420 KB on the wire, and the list thumbnail is 38 KB."

## Generating variants on the server

The client should ask for a size, not manipulate images for the network:

```http
GET /media/p_123.jpg?w=360&q=70
Accept: image/jpeg
```

The server or CDN produces and caches variants. Benefits: one canonical original, no client CPU cost, and the ability to change sizes without an app release. Use a resizing CDN or an image service with a signed URL so the variant is not public forever.

If a third-party image service is involved, the app needs a token that is safe to expose. Use a URL-restricted token, not an admin key.

## The on-disk cache

React Native's `Image` does cache, but with little control. For product surfaces you need your own bounded cache:

- A directory per resource class: `media/orders/`, `media/inspections/`.
- Filenames derived from a content hash or the media id plus variant, so the same URL maps to one file.
- Metadata in SQLite: id, variant, bytes, last access, pinned flag.
- An LRU eviction when total bytes exceed a budget (say 200 MB) or the OS reports low disk.
- A pinned set that is never evicted: today's route, the active job's photos.

```ts
async function getMedia(id: string, w: number) {
  const key = `${id}@${w}`;
  const hit = await mediaCache.lookup(key);          // sqlite + file exists
  if (hit) return hit.uri;
  const file = await downloadToTmp(urlFor(id, w));
  await mediaCache.insert(key, file);                 // atomic rename
  return file;
}
```

Two rules make this robust. Write downloads to a temporary file and rename atomically, so a partial download is never served. And verify the file exists on lookup, because the OS can clear caches under pressure without telling you.

## Offline capture and upload

A field app photographs things offline all day. The flow:

1. Capture to the app's document directory, not the camera roll.
2. Insert a `media` row: local path, entity id, state `local`.
3. Create the outbox entry that uploads it, with the media id as the key.
4. Upload in the background, with progress and a cancel.
5. On success, store the server id, delete the local original if policy allows, keep a thumbnail.

Never rely on the camera roll as storage; the user can delete it, and iOS may clear "recently deleted" automatically.

Also: a phone with 200 photos and no disk is a real failure. Check free space before capture and warn, rather than throwing an IO error at the worst moment.

## Documents and downloads

PDFs, spreadsheets, and offline packs follow the same pattern with one addition: integrity. A downloaded file can be truncated or corrupted; verify a checksum or content length and re-download on mismatch.

For "offline packs" (a site's drawings, a product catalogue), make the pack a versioned unit: download the manifest, fetch missing files, verify, then atomically switch the active version. That way a partial update never leaves the user with a half-updated pack.

## Cache invalidation that is honest

Media changes. A signature image, a site photo, a corrected drawing. Invalidate by identity, not by time:

- Content-addressed URLs (`/media/abc123?v=7`) mean a change is a new URL and the old one can expire naturally.
- If URLs are stable, store the version in the metadata and refetch when it differs.
- Never use "cache for one hour" as the only rule; the user will see the old drawing after the office uploads the new one.

When the user must see current data, give them a refresh action, and label the age of what they are looking at.

## Storage budgets and the OS

The operating system will clear caches when it needs space. It may also back up your files, which counts against the user's iCloud quota and can get the app rejected for storing regenerable data in Documents on iOS.

Rules:

- Caches go in the cache directory; user-created files go in the document directory.
- Mark cache files as excluded from backup.
- Assume any cached file can vanish; the app must recover by re-downloading.
- Never store the only copy of a user's photo in the cache directory.

:::practice "Bound the cache"
1. Download ten images and record total bytes on disk.
2. Add metadata with variant and last access, and an LRU eviction at a small budget.
3. Pin two images and confirm eviction skips them.
4. Clear the cache directory by hand and confirm the app recovers without a crash.
5. Capture offline, queue the upload, and confirm the file survives a restart.
:::

:::resources
WATCH | Media and caching — variants, disk budgets, and offline capture (search: react native image caching disk cache expo file system) | https://www.youtube.com/results?search_query=react+native+image+caching+disk+cache+expo+file+system | state the three image sizes
READ | Expo documentation, "FileSystem" and "Image" | — | check your cache directory choice
:::

:::checklist
- Every image has a defined capture, upload, and display size.
- Display variants come from the server, sized to the screen.
- The disk cache is bounded, has metadata, and evicts by LRU with pins.
- Downloads are atomic and verified.
- Cached files are treated as disposable; user files are not in the cache.
