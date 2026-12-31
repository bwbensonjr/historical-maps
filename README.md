# Historical Maps

A collection of maps related to area and ancestry.

## Maps 

- [Atlas of the City of Cambridge 1916](https://curiosity.lib.harvard.edu/scanned-maps/catalog/44-990012143240203941)
  - Example download link: https://mps.lib.harvard.edu/assets/images/drs:6592068/full/full/0/default.jpg?download=true

- [Atlas of the City of Boston - 1912](https://curiosity.lib.harvard.edu/scanned-maps/catalog/44-990046907720203941)
  - Example download link: https://mps.lib.harvard.edu/assets/images/drs:45087175/full/full/0/default.jpg?download=true

## Large files (Backblaze B2)

Atlas scans and stitched maps are too large for git. They are stored in the
private Backblaze B2 bucket `historical-maps` and tracked here with
[DVC](https://dvc.org): git holds small pointer files (such as
`maps/Boston-1912/scans.dvc`) that record each file's hash, and DVC fetches
the content on demand. Small text files (`pages.csv`, `atlas.toml`) stay in
git.

### Setup

Install the tools (`uv`, `fnox` and Python come from `mise`):

```bash
uv sync                     # installs dvc[s3] into .venv
```

The B2 application key is in `fnox.toml` as age ciphertext, readable with the
age identity in `~/.config/fnox/age.txt`. DVC reads it from the
`AWS_ACCESS_KEY_ID` (B2 keyID) and `AWS_SECRET_ACCESS_KEY` (B2 applicationKey)
environment variables. Either prefix commands with `fnox exec --`, as below,
or run `eval "$(fnox activate bash)"` (or your shell) once so they load
whenever you are in this repo. To replace the key, run these in the repo root
and enter the values at the hidden prompt:

```bash
fnox set AWS_ACCESS_KEY_ID
fnox set AWS_SECRET_ACCESS_KEY
```

### Fetch

```bash
fnox exec -- uv run dvc pull                            # everything
fnox exec -- uv run dvc pull maps/Cambridge-1916/scans  # one atlas
```

### Add or change large files

```bash
uv run dvc add maps/Boston-1912/scans       # or a mosaic file
git add maps/Boston-1912/scans.dvc maps/Boston-1912/.gitignore
git commit -m "..."
fnox exec -- uv run dvc push
```

Push after every commit that changes a `.dvc` file, or others will see
pointers to content that is not in B2. To have `git push` run `dvc push` for
you, run `uv run dvc install` (optional; it needs the key on every machine).

### Check

```bash
uv run dvc status                   # local files match their pointers?
fnox exec -- uv run dvc status -c   # everything pushed to B2?
```

Each atlas's `pages.csv` lists the Harvard image URL of every scan, so the
scans can also be downloaded again from the library with the `map-tools`
`atlas-fetch` skill as a last resort.
