# Design

## Context

The repo currently has two atlas folders (`maps/Boston-1912`, `maps/Cambridge-1916`), each with an uncommitted `pages.csv` and a `scans/` folder of 5000 px JPEGs (128 MB and 129 MB) written by the `map-tools` `atlas-fetch` skill. `atlas-stitch` will add mosaics, likely hundreds of MB each. The B2 bucket `historical-maps` exists; no application key has been created for this project yet. Git LFS 3.8.1 is installed via mise; DVC, rclone and git-annex are not. Python tooling uses `uv`.

## Goals / Non-Goals

**Goals:**
- Pointer files in git, content in B2, fetch on demand per atlas.
- Zero server to run; works with B2 alone.
- A recoverable, verified copy of the existing scans before anything local is deleted.

**Non-Goals:**
- Public web hosting of scans or mosaics (a separate later concern; the bucket stays private).
- Tracking `atlas-stitch` intermediate caches or previews.
- CI that pulls data (not needed until there are automated builds).
- Versioning policy beyond what content-addressed storage gives for free.

## Decisions

### Use DVC with B2's S3-compatible API
DVC keeps a `.dvc` pointer file (YAML with MD5 and size) per tracked file or directory, and stores content in a content-addressed remote. B2 is a first-class S3 target via `endpointurl`.

Alternatives:
- **Git LFS:** works with git transparently and is already installed, but its content lives on the LFS server tied to the git host (GitHub: 1 GB free, then paid data packs). Pointing LFS at B2 needs a custom transfer agent (e.g. `lfs-s3`) or a self-run LFS server, which every clone must also install and configure. Pulls are automatic on checkout, which is the opposite of on-demand for multi-GB mosaics.
- **git-annex with an S3 special remote:** capable and supports B2, but heavier conceptually (symlinked files, `annex` branch, its own sync model) and less common in Python workflows.
- **rclone + a hand-written manifest:** minimal, but re-implements hashing, caching and partial pull that DVC already provides.

DVC fits: plain-text pointers reviewable in PRs, explicit `dvc pull <path>` for one atlas, `dvc status` for integrity, no server.

### Track at the `scans/` directory level
One `maps/<atlas>/scans.dvc` per atlas, not one per JPEG. This keeps git noise low (one line changes when plates are added) while DVC still stores and dedupes each file individually, so adding one plate uploads one file. Mosaics will be tracked per file (`maps/<atlas>/mosaic.tif.dvc` or similar) since they are single large outputs. `pages.csv`, `atlas.toml` and other small text stay in git.

### Remote layout and configuration
- `.dvc/config` (committed): remote `b2` as default, `url = s3://historical-maps/dvc`, `endpointurl = https://s3.<region>.backblazeb2.com`. The region comes from the bucket's endpoint shown in the B2 console.
- Credentials reach DVC only as the environment variables `AWS_ACCESS_KEY_ID` (B2 key id) and `AWS_SECRET_ACCESS_KEY` (B2 application key), supplied by fnox (next decision). No credential is written to `.dvc/config` or `.dvc/config.local`.
- A B2 application key restricted to the `historical-maps` bucket with read and write capabilities, not the master key.
- The `dvc/` prefix leaves room in the bucket for other uses (for example a public `mosaics/` area later).

### Manage the B2 key with a project-level fnox file encrypted with age
The user already keeps secrets in fnox with an age provider (global config at `~/.config/fnox/config.toml`, identity at `~/.config/fnox/age.txt`). A repo-level `fnox.toml` declares an `age` provider with the same recipient and holds the two secrets as age ciphertext, stored with `fnox set` (hidden prompt, so the key never appears in shell history or chat). DVC runs with them either through `fnox exec -- uv run dvc ...` or after `fnox activate` loads them on entering the repo.

- **Project file, not global:** under the AWS variable names, a global secret would give every shell those credentials and could confuse AWS tools in other projects. The repo file scopes them to this repo.
- **Committed:** the file holds only ciphertext that the user's untracked age identity can decrypt, so it is safe in git even if the repo is public, and travels with every clone. Another contributor would need their age recipient added and the file re-encrypted (`fnox reencrypt`).
- **The repo can stay public:** with a private bucket, the committed references and bucket name allow no downloads without a key.

Alternatives: `dvc remote modify --local` writes the key in plain text to the git-ignored `.dvc/config.local`, which is simpler but leaves an unencrypted secret on disk and is separate from the user's existing secret store. Plain `export` lines in a shell profile have the same drawback and leak into every shell.

### Install DVC through uv
Add a minimal `pyproject.toml` with `dvc[s3]` as a dev dependency and run it as `uv run dvc ...`, matching the user's Python tooling. A global `uv tool install "dvc[s3]"` is documented as an option.

### Migrate by tracking in place
Run `dvc add` on the existing `scans/` folders (DVC moves content into `.dvc/cache` and links it back), `dvc push`, then prove recovery by moving the local cache and workspace copies aside (not deleting), `dvc pull`, and comparing hashes against a checksum list taken before migration. Only after that succeeds are the set-aside copies removed.

## Risks / Trade-offs

- [Credentials leak into git] → only age ciphertext is committed, in `fnox.toml`; verify with `git grep` for the plain key id and `fnox check` before the first commit.
- [Losing the age identity makes the key unrecoverable] → the key can be regenerated in the B2 console and stored again with `fnox set`; the identity is already backed up as part of the user's dotfile secrets setup.
- [Running `dvc` without fnox] → it fails with an authorization error and changes nothing; the README shows the `fnox exec` form, and `fnox activate` removes the need for it.
- [Local cache doubles disk use] → DVC's default `reflink` on APFS makes the cache and workspace share blocks; set `cache.type` to `reflink,copy` explicitly so this is deterministic.
- [Losing the existing scans during migration] → checksums first; move aside instead of delete; delete only after a verified round trip. The scans can also be re-fetched from Harvard as a last resort since `pages.csv` records their sources.
- [B2 egress and transaction costs] → small at this scale (B2 offers free egress up to 3x stored data per month); per-atlas pulls avoid downloading everything.
- [Forgetting `dvc push` after commit] → document the order and keep pushes manual for now; DVC's git hooks (`dvc install`, which make `git push` run `dvc push`) are documented as an opt-in, since they slow every `git push` and need credentials on each machine.
- [DVC adds a tool to learn] → README covers the four commands needed (`pull`, `add`, `push`, `status`).

## Migration Plan

1. Record SHA-256 of every existing scan.
2. Initialise DVC and configure the B2 remote; store the B2 key in the repo's `fnox.toml`.
3. `dvc add` both `scans/` folders; commit pointers, `.gitignore` updates and `pages.csv`.
4. `dvc push`; confirm objects in the bucket.
5. Move workspace scans and `.dvc/cache` aside; `dvc pull`; compare to step 1.
6. Remove the set-aside copies only after a match.

Rollback: `dvc pull` restores files, then remove the `.dvc` pointers and the DVC ignore entries; content remains in B2 until deliberately deleted.
