# 17 · Object storage

> Object storage is not a filesystem. It is a key-value store for bytes over HTTP, and every surprise it gives you comes from treating it like a directory.

## The model

A bucket holds objects. An object is a key plus bytes plus metadata. There are no real directories: `reports/2028/01.csv` is one key containing slashes, which the console draws as folders and the API does not believe in.

What you get: durability (eleven nines, usually), effectively unlimited size, HTTP access, lifecycle rules, versioning, and fine-grained access from other services.

What you do not get: rename (it is a copy plus a delete), append, partial update, locking, or low-latency random writes. That list is why databases do not live in object storage.

## The commands

```bash
aws s3 ls s3://customer-uploads/
aws s3 cp report.csv s3://customer-uploads/2028/01/report.csv
aws s3 sync ./dist s3://customer-site/ --delete --dryrun
aws s3api head-object --bucket customer-uploads --key path/to/file
aws s3 presign s3://customer-uploads/report.csv --expires-in 900
```

`--dryrun` before `--delete`, always. The same rule as `rsync`, for the same reason.

Note `presign`: a time-limited URL is the right way to let a browser download a private object. It beats making the bucket public, and it beats proxying 500 MB through your app server.

## Keys, and why naming matters

Listing is lexicographic. A key that starts with a timestamp sorts naturally and lets you list a range efficiently: `2028/01/31/09/events.jsonl`. A key that starts with a random id sorts randomly, which is fine for direct access and bad for "give me everything from today".

Never put a sequential counter at the front of millions of keys if you will scan them; you will get slow listings and uneven load on some providers' internals.

## Permissions: the three settings that cause incidents

1. **Public access.** A bucket or object with a public-read policy is on the internet. Check with one command:

```bash
aws s3api get-bucket-policy-status --bucket customer-uploads
aws s3 ls s3://customer-uploads/ --no-sign-request   # works only if public
```

2. **Block public access.** Most providers offer an account-level switch that overrides any policy. Turning it on is the single highest-value security change in many accounts.
3. **Cross-account access.** A bucket policy with `"Principal": "*"` and no condition is open. Read it as a sentence before you approve it.

## Versioning and delete protection

```bash
aws s3api put-bucket-versioning --bucket customer-uploads \
  --versioning-configuration Status=Enabled
aws s3api list-object-versions --bucket customer-uploads --prefix report.csv --max-items 5
```

With versioning on, a delete writes a delete marker; the data is still there. With MFA delete or object lock, even an administrator cannot destroy history for a retention period. If the customer's data has a legal retention requirement, this setting is the requirement made real.

The catch: versions accumulate. A versioned bucket with a nightly job overwriting 10 GB will hold months of data. Pair versioning with a lifecycle rule that expires non-current versions after N days.

## Lifecycle rules

```
- transition to infrequent access after 30 days
- transition to archive after 90 days
- expire after 365 days
- abort incomplete multipart uploads after 7 days
```

That last rule is the one nobody writes and everybody needs. A failed multipart upload leaves parts that are invisible in a listing and billed normally. Accounts have thousands of gigabytes of orphaned parts. Write the rule on day one of any account you touch.

## Encryption and the key question

Objects are encrypted at rest by default on every major provider. The question that matters is not "is it encrypted" but "who can decrypt it, and does the customer's policy require their own key".

- Provider-managed key: simple, no extra work, fine for most data.
- Customer-managed key: you control rotation and access; needed for some compliance regimes.
- Client-side encryption: the provider never sees plaintext; expensive to operate, rarely worth it for an FDE.

Ask the security team once, write the answer in your map, and stop guessing.

## Consistency, and the read-after-write trap

Modern object storage is strongly consistent for new objects on the major providers, but old systems and some bundled services are not. The pattern that still bites: write an object, then immediately list the prefix from another process, and find nothing. The fix is to trust the write response with the key you already know, not a listing.

## Cost shape, in one paragraph

You pay for storage per gigabyte-month, for requests, and for egress out of the provider. Egress is the expensive one, and it is the one an application design can avoid: serve through a CDN, keep compute in the same region, and never proxy large files through an application server that bills for bandwidth.

Also: storage-class choices matter at scale. Putting 50 TB of logs in the hot class when nobody reads them after a week is a monthly bill you will be asked to explain.

:::resources
WATCH | Object Storage Explained | https://www.youtube.com/results?search_query=object+storage+explained+s3 | 25 min; the model, and how it differs from a filesystem
WATCH | AWS S3 Tutorial | https://www.youtube.com/results?search_query=aws+s3+tutorial+cli | 45 min; buckets, policies, versioning, CLI
READ | AWS — S3 security best practices | https://docs.aws.amazon.com/AmazonS3/latest/userguide/security-best-practices.html | the checklist to run on any bucket you meet
:::

:::practice "Bucket hygiene"
1. Create a bucket, upload a file, and prove it is not public (`--no-sign-request` must fail).
2. Turn on versioning, delete an object, and restore the previous version.
3. Start a multipart upload and abandon it. Find the orphaned parts and write the lifecycle rule that would have cleaned them.
4. Generate a presigned URL with a 60-second expiry. Fetch it before and after expiry.
:::

:::checklist
- I know keys are not directories.
- I check public access on every bucket I meet.
- I pair versioning with an expiry rule.
- I always add the abort-incomplete-uploads lifecycle rule.
- I can explain why a presigned URL beats a public object.
:::
