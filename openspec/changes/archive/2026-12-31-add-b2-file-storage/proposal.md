# Proposal

## Why

Atlas scans and stitched mosaics are too large for plain git (the first two atlases are already 73 JPEGs, about 257 MB, and full-resolution scans or mosaics will be far larger), yet they are the project's core content. Today they exist only on one laptop, uncommitted, so a disk failure would lose them. A Backblaze B2 bucket (`historical-maps`) now exists to hold them durably while the git repository stays small.

## What Changes

- Large binary map files (atlas scans and stitched mosaics) are stored in the B2 bucket `historical-maps`; git tracks only small, human-readable pointer files that identify each file by content hash.
- Contributors can fetch all large files, or only those of one atlas, on demand after a clone, and push new or changed ones back to B2.
- B2 credentials are kept out of the repository; the repo records only the bucket and endpoint.
- The Boston 1912 and Cambridge 1916 scans (with their `pages.csv`) become the first tracked files, and serve as the end-to-end test: push, delete locally, fetch, verify byte-identical.
- Documentation in `README.md` describes setup, fetch, add and push.

## Capabilities

### New Capabilities

- `large-file-storage`: how large map files are tracked in git by reference, stored in the B2 bucket, fetched on demand, added, verified and protected (credentials, accidental commit of raw binaries).

### Modified Capabilities

None (no existing specs).

## Impact

- New dependency: DVC with S3 support (`dvc[s3]`), managed with `uv`; see design.md for why DVC over Git LFS and git-annex.
- New repo files: `.dvc/config`, `fnox.toml` (B2 key as age ciphertext), `.dvcignore`, per-atlas `scans.dvc` pointer files, `.gitignore` entries generated for tracked data, `pyproject.toml`.
- External system: Backblaze B2 bucket `historical-maps` (S3-compatible API), plus a B2 application key managed with fnox and age.
- Storage cost: about 0.26 GB now, growing with each atlas and mosaic.
- Workflow: `atlas-fetch` and `atlas-stitch` outputs gain a "track and push" step before commit.
