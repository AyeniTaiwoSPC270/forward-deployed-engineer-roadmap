# Uploads: the flow that breaks on large files

> Uploads look trivial and fail at scale: a 4 GB video, a flaky connection at 90%, a phone that kills the tab. The frontend job is progress, resumability, and never leaving the user guessing.

## The simple version, done properly

```tsx
<form onSubmit={onSubmit}>
  <input type="file" accept="image/*" onChange={e => setFile(e.target.files?.[0])} />
  <button disabled={!file || loading}>Upload</button>
</form>
```

```ts
const form = new FormData();
form.append("file", file);
const res = await fetch("/api/uploads", { method: "POST", body: form });
```

Do not set `Content-Type` manually; the browser sets the multipart boundary.

Client-side checks before sending:

- **Type**: check `file.type` *and* the extension, and still validate server-side. `file.type` is client-supplied.
- **Size**: reject early with a clear limit and the actual number.
- **Dimensions** for images, using `createImageBitmap` or an `Image` with an object URL.

## Progress

`fetch` has no upload progress. Use `XMLHttpRequest`, which does.

```ts
const xhr = new XMLHttpRequest();
xhr.upload.onprogress = (e) => { if (e.lengthComputable) setPct(Math.round((e.loaded / e.total) * 100)); };
xhr.open("POST", "/api/uploads");
xhr.send(form);
```

Show a percentage and a cancel button. A spinner with no number on a 200 MB upload is where users close the tab.

## Presigned URLs

For anything larger than a few megabytes, do not proxy bytes through your API.

1. The client asks the API for a presigned URL (with the content type and size).
2. The client `PUT`s the file directly to object storage.
3. The client tells the API the upload finished.

```ts
const { url, key } = await api.post("/uploads/presign", { name: file.name, size: file.size, type: file.type });
await fetch(url, { method: "PUT", body: file, headers: { "Content-Type": file.type } });
await api.post("/uploads/complete", { key });
```

Benefits: no payload through your server, no request timeout on large files, and the storage provider handles retries.

Requirements: the presigned URL is short-lived, scoped to one key, and validates size and type. Never let the client choose the bucket path unchecked.

## Multipart upload for big files

Storage providers require multipart above ~100 MB (S3 requires it above 5 GB).

1. **Initiate**, receiving an upload id.
2. **Split** the file into 5–10 MB parts with `file.slice(start, end)`.
3. **Upload parts in parallel** (3–5 at a time), collecting ETags.
4. **Complete** with the part list.

Resumability comes from remembering the uploaded parts by index, so a retry skips what succeeded.

```ts
const parts = Array.from({ length: Math.ceil(file.size / CHUNK) }, (_, i) => ({
  index: i, blob: file.slice(i * CHUNK, Math.min((i + 1) * CHUNK, file.size)),
}));
```

Parallelism matters: five concurrent parts often yields 3–5× the throughput of one.

## Resumability across sessions

A 20-minute upload that fails at 95% is a lost hour.

- **Persist the upload id and completed parts** in IndexedDB (or `localStorage` for the metadata).
- **On return**, offer to resume, not to restart.
- **Expire** the record after a day, since the presigned URLs and the multipart session will have lapsed.

```ts
await idb.put("uploads", { fileId, uploadId, parts: done, name: file.name, size: file.size });
```

## Previews and validation

- **Images**: `URL.createObjectURL` and revoke it when done, or memory leaks.
- **CSV**: parse the header row so the user maps columns before uploading a large file.
- **Video**: do not preload the whole file; use a poster from the first frame if needed.

```tsx
const src = useMemo(() => file ? URL.createObjectURL(file) : null, [file]);
useEffect(() => () => { if (src) URL.revokeObjectURL(src); }, [src]);
```

## Drag, drop, and paste

```tsx
<div onDragOver={e => { e.preventDefault(); setOver(true); }}
     onDrop={e => { e.preventDefault(); addFiles(e.dataTransfer.files); }}>
```

`preventDefault` on `dragover` is required or the drop never fires. Also handle **paste** (`Ctrl+V`) for screenshot workflows: paste into a chat or a ticket is an expectation.

Give the drop zone a keyboard path: a real file input, visually hidden but focusable, with a label.

## Multiple files, queues, and ordering

For several files, run a queue with a concurrency limit (3–4), show per-file progress, and allow retry per file rather than restarting the batch.

```ts
const queue = files.map(f => ({ file: f, status: "queued" as const, pct: 0 }));
```

Cancelling one file must not cancel the batch, and a failure must not stall it.

## Client-side image optimisation

A phone photo is 4–8 MB; a thumbnail does not need that.

```ts
const bitmap = await createImageBitmap(file);
const canvas = new OffscreenCanvas(1600, Math.round(1600 * bitmap.height / bitmap.width));
const ctx = canvas.getContext("2d")!;
ctx.drawImage(bitmap, 0, 0, canvas.width, canvas.height);
const blob = await canvas.convertToBlob({ type: "image/webp", quality: 0.82 });
```

Do it in a worker for large images so the UI does not freeze, and keep the original if the server needs it.

## Limits, quotas, and failure messages

Make the rules visible before the upload:

```tsx
<p className="hint">Up to 10 files, 25 MB each. PNG, JPG, PDF.</p>
```

And make failures specific:

| Failure | Message |
|---|---|
| 413 | "This file is 34 MB; the limit is 25 MB." |
| 415 | "PDFs are supported, not .docx." |
| network drop | "Upload interrupted at 60%. Resume?" |
| expired URL | "The upload link expired. Retrying…" |

"Upload failed" tells the user nothing and costs a support ticket.

## Security notes

- **Validate the content type server-side**, by sniffing the bytes, not trusting the header.
- **Never serve user uploads from your app's origin** without a separate host or a sandbox; an uploaded HTML file on your origin is stored XSS.
- **Strip EXIF** if location data should not be kept.
- **Virus scan** asynchronous uploads before making them public.

## A checklist

- Type and size validated on the client, and again on the server.
- Progress shown as a number, with cancel.
- Large files use presigned multipart uploads, not a proxied POST.
- Interrupted uploads can resume.
- Errors name the file, the limit, and the next action.
- Uploads are served from a separate origin.

:::practice "Upload a 1 GB file"
1. Build a single-file upload with percentage progress and cancel.
2. Switch to presigned URLs and confirm bytes never touch your API.
3. Implement multipart with five concurrent parts and measure throughput.
4. Persist progress and resume after a deliberate failure at 80%.
5. Downscale an image client-side and compare the uploaded size.
6. Serve an uploaded file from a separate origin and verify the isolation.
:::

:::resources
WATCH | Uploads: the flow that breaks on large files — lecture (search: frontend engineering react) | https://www.youtube.com/results?search_query=frontend+engineering+react+uploads+flow+breaks+large+files | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- Progress is a number, with cancel, and interrupted uploads resume.
- Large files go direct to storage via short-lived presigned URLs.
- Uploaded content is validated server-side and served from a separate origin.
:::
