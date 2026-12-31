# large-file-storage Specification

## Purpose

Keeps large map files (atlas scans and stitched mosaics) in the Backblaze B2 bucket `historical-maps` while git holds only small references to them, so the repository stays light and the files stay safe and retrievable.

## Requirements

### Requirement: Large files tracked by reference
Atlas scan directories and stitched mosaic images SHALL be tracked in git only through small text pointer files that identify the content by hash. The binary files themselves SHALL NOT be committed to git.

#### Scenario: Tracking an atlas scan directory
- **WHEN** a contributor tracks `maps/Boston-1912/scans/` and commits
- **THEN** the commit contains a pointer file for that directory and an ignore entry for it, and no JPEG files

#### Scenario: Repository size stays small
- **WHEN** both existing atlases are tracked and committed
- **THEN** the git objects added by that commit total less than 1 MB

### Requirement: Remote storage in B2
Tracked file content SHALL be stored in the B2 bucket `historical-maps`, addressed by content hash, so identical content is stored once.

#### Scenario: Pushing tracked files
- **WHEN** a contributor with valid credentials pushes after tracking new files
- **THEN** every tracked file's content is present in the bucket and a repeat push uploads nothing

### Requirement: On-demand retrieval
A contributor SHALL be able to retrieve all tracked files, or only those under a chosen path, from a fresh clone with one command.

#### Scenario: Fetching everything after a clone
- **WHEN** a contributor clones the repo, configures credentials and fetches all data
- **THEN** every tracked file appears at its recorded path

#### Scenario: Fetching a single atlas
- **WHEN** a contributor fetches only `maps/Cambridge-1916/scans`
- **THEN** that atlas's scans appear and other atlases' scans are not downloaded

#### Scenario: Missing credentials
- **WHEN** a contributor fetches without B2 credentials configured
- **THEN** the command fails with an authentication error and leaves the working tree unchanged

### Requirement: Integrity verification
Retrieved files SHALL be verified against the hash recorded in git, and a contributor SHALL be able to check whether local files match their pointers.

#### Scenario: Round trip is byte-identical
- **WHEN** tracked scans are pushed, deleted locally and fetched again
- **THEN** each file's hash matches the value recorded before deletion

#### Scenario: Detecting local changes
- **WHEN** a tracked scan is modified locally and the status check runs
- **THEN** the check reports that the tracked directory has changed

### Requirement: Credentials kept out of the repository
B2 key ids and application keys SHALL NOT be stored in any git-tracked file; the repository SHALL record only the bucket name and endpoint.

#### Scenario: Committed configuration is secret-free
- **WHEN** a contributor configures credentials as documented and runs `git status` and `git diff`
- **THEN** no tracked or untracked-but-unignored file contains the key id or application key

### Requirement: Existing scans preserved
The existing Boston 1912 and Cambridge 1916 scans SHALL be stored in B2 and confirmed recoverable before any local copy is removed or replaced. Their small `pages.csv` files SHALL be committed to git directly.

#### Scenario: Migration of existing scans
- **WHEN** the change is applied
- **THEN** all 37 Boston and 36 Cambridge scans are retrievable from B2 and match their pre-migration hashes, and both `pages.csv` files are in git

### Requirement: Setup and usage documented
The repository README SHALL describe how to install the tooling, configure B2 credentials, fetch data, and add and push new large files.

#### Scenario: Following the README on a fresh clone
- **WHEN** a contributor follows the README on a fresh clone
- **THEN** they obtain the Cambridge 1916 scans without consulting other sources
