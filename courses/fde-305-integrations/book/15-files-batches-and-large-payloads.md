# Files, batches, and large payloads

> Most integrations eventually move a file: a CSV of invoices, a PDF contract, a nightly export. Files break every assumption that JSON APIs encourage — size, integrity, partial failure, and ordering.

## When a file is the interface

Files are the right integration when:

- The volume is large and the cadence is periodic (a nightly catalogue).
- The counterparty is a legacy system or a human with a spreadsheet.
- The data must be reviewed before it is applied (a finance export).
- The vendor's API is limited or expensive, and a batch endpoint exists.

They are the wrong interface when the user expects a response in seconds, or when the data needs per-record error reporting and retry.

## The transfer contract

Write it down, because half of file integration failures are contract ambiguities:

- **Format**: CSV with a header, UTF-8, comma, quoted fields, CRLF or LF.
- **Naming**: `invoices_2027-08-12_001.csv`, so duplicates are detectable.
- **Location**: an SFTP directory, an S3 prefix, or an authenticated endpoint.
- **Direction**: who writes, who reads, who deletes.
- **Schedule**: when the file appears, with a tolerance.
- **Acknowledgement**: a `.done` marker, a receipt file, or an API call.
- **Failure**: what the sender does if no acknowledgement arrives.

The acknowledgement is the part people skip. Without it, the sender retries, and the receiver imports twice.

## Atomic placement

A file that is still being written must never be read. Use atomic moves:

- Write to a temporary name (`.tmp`, a random suffix), then rename to the final name.
- For object storage, upload then copy, or use a multipart upload that only becomes visible on completion.
- Write a marker file after the data file, and have the reader wait for the marker.

A reader that polls for `*.csv` and finds a half-written file will import garbage, and the failure is intermittent.

## Validation before applying

Treat every file as hostile input:

1. **Size and count** within expected bounds.
2. **Header** matches the expected columns exactly, in order.
3. **Encoding** is UTF-8; reject the file rather than mangling names.
4. **Types** per row, with a clear error per line.
5. **Referential checks**: the customer id exists.
6. **Cross-record checks**: totals match the sum of lines.

Then a policy: reject the whole file, or accept the valid rows and report the rest. For finance and stock, reject the whole file. For a contact import, partial acceptance with a report is kinder.

State the policy in the contract.

## Idempotency for files

A file may arrive twice. Make the import idempotent:

- A checksum of the file contents, stored with the import record; a repeat is a no-op.
- A natural key per row, with an upsert.
- A file id from the sender, in the name or a manifest.

The checksum catches an exact repeat; the natural key catches a re-sent file with a different timestamp. Use both.

## Large uploads from a client

When the client's app or browser uploads:

- **Direct to object storage** with a signed URL, not through your API. Your API should not proxy gigabytes.
- **Multipart** with resumable parts, so a dropped connection does not restart.
- **Progress and cancel**, because a 200 MB upload on a phone needs both.
- **Checksum** on completion; reject a mismatch.
- **Virus scan** before the file is available to anyone.

A signed URL should be narrow: one object, one method, an expiry in minutes, and a size limit.

## Downloading and generating exports

- Generate asynchronously; do not stream a large report inside a request.
- Store the artefact with an expiry (a day is typical) and a signed URL.
- Tell the user when it is ready, by email or notification.
- Cap the size, and paginate the export if it exceeds it.
- Charge attention to PII: an export is the most likely data leak in the system.

Every export is a risk. Log who exported what, and alert on a sudden increase.

## Checksums, compression, and encoding

- **Checksums**: SHA-256 for integrity, in the manifest or header.
- **Compression**: gzip for text, zstd where both sides support it; verify after decompression.
- **Encoding**: UTF-8 everywhere, with a BOM tolerated on input and never written.
- **Line endings**: accept both, write one, and document it.
- **Escaping**: use a real CSV writer; never concatenate strings with commas in them.

These small decisions produce the "why are there weird characters in the report" tickets.

## Retention and deletion

- Keep the raw file for a bounded period, for reprocessing.
- Delete after the retention window, per the contract and the privacy policy.
- Store the parsed result separately, so reprocessing does not need the file.
- Never keep a file containing personal data in a public bucket, even briefly.

## When the batch fails

At 2 a.m., a nightly import fails, and nobody notices until the shop opens. Prevent:

- **An alert on missing file** by the expected time.
- **An alert on a validation failure**, with the first ten errors.
- **A runbook** with the three most likely causes and the fix for each.
- **A manual re-run** that is safe and documented.

The batch is a job like any other: it needs monitoring, not hope.

:::practice "Import a file safely"
1. Define the contract for one file: name, format, location, acknowledgement.
2. Write the reader to wait for a marker and validate the header.
3. Add a checksum idempotency check and a per-row natural key.
4. Choose reject-all or partial, and report the failures.
5. Add an alert for a missing file and a safe re-run command.
:::

:::resources
WATCH | Files and batches — atomic placement, validation, and idempotency (search: file based integration csv sftp atomic checksum best practices) | https://www.youtube.com/results?search_query=file+based+integration+csv+sftp+atomic+checksum+best+practices | list the contract items
READ | your client's sample file, in full | — | find one validation gap
:::

:::checklist
- The file contract covers name, format, schedule, and acknowledgement.
- Files are placed atomically and read only after a marker.
- Every file is validated before any row is applied.
- Imports are idempotent by checksum and natural key.
- Missing and failed files alert, with a safe re-run.
