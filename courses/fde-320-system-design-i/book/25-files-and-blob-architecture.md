# Files and blob architecture

> A database is a poor file system. Put bytes in object storage, keep metadata in the database, and let a signed URL do the transfer.

## The split

- **Object storage** (S3 and friends): the bytes.
- **Database**: the metadata — owner, content type, size, checksum, status, access rules.
- **CDN**: delivery of public or cacheable content.

Storing blobs in the database seems simpler and becomes a liability: backups grow, replication copies bytes, and every query touches a table with megabytes per row.

## The upload path

1. The client asks your API for an upload: filename, size, type.
2. The API validates the request and returns a signed URL with a short expiry and a maximum size.
3. The client uploads directly to storage.
4. The client confirms; the API verifies the object exists and matches the checksum.
5. The API creates the metadata row, status `pending_scan` or `ready`.

Why direct: your API should never proxy gigabytes. It also keeps the large transfer off your request budget.

## Signed URLs

- One object, one method, an expiry of minutes, and a size range in the policy.
- Content type enforced by the policy, so an executable cannot be uploaded as an image.
- A random key, so the object cannot be guessed.
- For downloads of private files: a short-lived signed URL, generated per request, never stored.

A signed URL is a capability. Treat it as a secret with a lifetime.

## Validation

Never trust the declared type:

- Check the magic bytes against the extension.
- Re-encode images; this strips embedded scripts and normalises the format.
- Scan for malware before the file becomes accessible.
- Reject files over the size limit at the storage policy level, not only in code.

A file upload endpoint without validation is the most common route to a stored-XSS or malware incident.

## Images

- Store the original.
- Generate variants (thumbnails, display sizes) asynchronously, in a queue.
- Serve variants through a CDN with content-addressed or versioned URLs.
- Strip EXIF location unless the product needs it.

Variant generation is a queue job with a retry; a failed variant leaves the original visible, not a broken page.

## Serving

- Public content: CDN, long cache lifetime, versioned URLs.
- Private content: signed URL per request, short lifetime, no CDN caching.
- Range requests for large media, so video can stream.
- Correct `Content-Type` and `Content-Disposition`, especially for downloads.

## Lifecycle and retention

- A lifecycle policy moves old objects to colder storage and deletes after the retention period.
- Orphaned objects: uploaded but never confirmed. A cleanup job deletes them after a day.
- Deleted records: the metadata soft-deletes; a job removes the bytes after the grace period.
- Legal holds override deletion, and are recorded.

Storage grows silently; the lifecycle policy is the control that keeps it bounded.

## Cost

- Storage per GB-month, by tier.
- Requests per 1,000 operations: small, unless you list buckets frequently.
- Egress per GB: the line that surprises people, especially with video.
- CDN egress is usually cheaper than origin egress; use it.

Measure the cost per uploaded file and per delivered GB. A media feature that looks free at 100 users can dominate the bill at 100,000.

## Multi-tenant files

- Prefix keys by tenant, and enforce the prefix in the access policy.
- Never generate a signed URL for a key outside the caller's tenant.
- Audit downloads of sensitive documents.
- Consider per-tenant encryption keys where the contract requires it.

A missing tenant check in a download endpoint is a data breach with a single line of code.

## Backups and durability

- Object storage is durable by design, but versioning protects against overwrite and delete.
- Enable versioning for documents that matter, with a lifecycle rule to expire old versions.
- Cross-region replication for critical files, and a cost to match.
- A restore test: fetch a deleted version from a month ago.

## The metadata schema

```sql
create table files (
  id            uuid primary key,
  tenant_id     uuid not null,
  owner_id      uuid not null,
  key           text not null unique,
  content_type  text not null,
  size_bytes    bigint not null,
  checksum      text not null,
  status        text not null,       -- pending | scanning | ready | rejected
  created_at    timestamptz not null default now(),
  deleted_at    timestamptz
);
```

The `key` is the storage path; the row is the truth about whether the file may be served.

## The review questions

- Where do bytes live, and where does metadata live?
- Can a client upload without a signed policy, and what limits it?
- Is every file validated and scanned before it is served?
- Is there a lifecycle policy, and a cleanup for orphans?
- Can a signed URL cross a tenant boundary?

:::practice "Build a safe upload"
1. Implement a signed upload URL with a size and type policy.
2. Verify the object and checksum on confirm.
3. Validate the magic bytes and re-encode an image.
4. Add a variant job and a CDN path.
5. Write the lifecycle policy and the orphan cleanup.
:::

:::resources
WATCH | File and blob architecture — signed URLs and validation (search: object storage signed url upload validation architecture) | https://www.youtube.com/results?search_query=object+storage+signed+url+upload+validation+architecture | draw the upload path
READ | your storage provider's presigned policy documentation | — | check your limits
:::

:::checklist
- Bytes are in object storage; metadata and access rules are in the database.
- Uploads use short-lived signed policies with size and type limits.
- Files are validated, scanned, and re-encoded before serving.
- Lifecycle, retention, and orphan cleanup are configured.
- Tenant isolation is enforced on every key and signed URL.
