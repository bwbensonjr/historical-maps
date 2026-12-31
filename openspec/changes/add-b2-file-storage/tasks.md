# Tasks

## 1. Safeguard existing scans

- [x] 1.1 Write SHA-256 checksums of every file in `maps/*/scans/` to a checksum list outside the repo (scratch or home directory) and verify it has 73 entries (37 Boston, 36 Cambridge)
- [x] 1.2 Make a plain copy of both `scans/` folders outside the repo and verify the copy with `shasum -c` against the list from 1.1

## 2. Tooling and B2 access

- [x] 2.1 Add `pyproject.toml` with `dvc[s3]` as a dev dependency, run `uv sync`, and verify `uv run dvc version` reports the s3 remote as supported
- [x] 2.2 User creates a B2 application key limited to bucket `historical-maps` (read and write) and notes the bucket's S3 endpoint; verify the key works with `uv run dvc` in 2.4 (no key is pasted into chat or files that git tracks)
- [x] 2.3 Run `dvc init`, add remote `b2` (`s3://historical-maps/dvc`, B2 `endpointurl`) as default, set `cache.type` to `reflink,copy`, and verify `.dvc/config` contains the bucket and endpoint and no secrets
- [x] 2.4 Create the repo's `fnox.toml` with an `age` provider using the recipient from the global fnox config; user runs `fnox set AWS_ACCESS_KEY_ID` and `fnox set AWS_SECRET_ACCESS_KEY` at the hidden prompt; verify `fnox check` resolves both, `fnox.toml` contains only ciphertext, and `fnox exec -- uv run dvc status -c` reaches the bucket without an authorization error
- [x] 2.5 Verify that no plain key is present in the repository: `git grep` for the key id finds nothing, `.dvc/config.local` does not exist, and `uv run dvc status -c` without fnox fails with an authorization error

## 3. Track and push the existing atlases

- [x] 3.1 Run `dvc add` on `maps/Boston-1912/scans` and `maps/Cambridge-1916/scans`; verify `scans.dvc` pointers exist and `git status` lists no JPEGs
- [x] 3.2 Run `dvc push` and verify it reports 73 files uploaded and that a second `dvc push` reports nothing to upload
- [x] 3.3 Commit the pointers, generated `.gitignore` entries, `.dvc/config`, `.dvcignore`, `fnox.toml`, `pyproject.toml`, `uv.lock` and both `pages.csv` files; verify the commit adds less than 1 MB of git objects

## 4. Verify the round trip

- [ ] 4.1 Move both `scans/` folders and `.dvc/cache` aside, run `dvc pull maps/Cambridge-1916/scans`, and verify only Cambridge scans return and they match the 1.1 checksums
- [ ] 4.2 Run `dvc pull`, verify all 73 files match the 1.1 checksums with `shasum -c`, and verify `dvc status` reports everything up to date
- [ ] 4.3 Modify one scan copy temporarily, verify `dvc status` reports the change, then `dvc checkout` to restore it and confirm the checksum matches again
- [ ] 4.4 Clone the repo into a temporary directory, run `fnox exec -- uv run dvc pull` there (the committed `fnox.toml` supplies the key), and verify all checksums match; then remove the set-aside copies from 4.1 (keep the clone for 5.1)

## 5. Documentation

- [ ] 5.1 Add a "Large files (Backblaze B2)" section to `README.md` covering install (`uv sync`), credentials (the committed `fnox.toml`, `fnox exec --` or `fnox activate`, and `fnox set` to replace the key), `dvc pull [path]`, adding scans or mosaics (`dvc add`, `git commit`, `dvc push`), `dvc status`, and the optional `dvc install` hooks; verify by following it in the 4.4 clone to fetch the Cambridge scans
- [ ] 5.2 Remove the temporary clone, and the out-of-repo copy from 1.2 only after 4.4 passes, and note in the README that `pages.csv` lists each scan's Harvard source for re-download as a last resort
