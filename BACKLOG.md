# SortPhotos · local maintenance AP backlog

Stand 2027-01-02; reviewed fork baseline `b1fa99e112d92640a2887c8bb970974de5a9ca53`. Owner decision 2027-01-02: digiKam is installed and is the primary photo-management solution; SortPhotos is a stable alternative, maintenance-only, no proactive AP feature rounds. Changes to personal photo libraries, destructive operations, metadata transfer and upstream changes are outside the current work. Use generated fixtures only; claim one AP per branch/PR and verify source files remain unchanged in previews.

| AP / priority | Outcome | Acceptance / state |
|---|---|---|
| SP-01 | Local dry-run plans and existing collision handling | Implemented: synthetic collision and stub Perl/process tests in repo; no claims about real media, OS-specific libraries or concurrent mutations. |
| SP-02 | Explain why dry-run records do not become operations even in quiet mode | Implemented (PR #1 merged): deterministic counts for missing dates, hidden and identical content; RED→GREEN, 33/33 synthetic tests (including actual tiny Perl stub process). No change to move/copy rules or real photos. |
| SP-03 P0 | Independently assess current dry-run and copy behavior on Windows and WSL | Synthetic files only, exact branch/revision, date/filter/duplicate case matrix, verify bytes and source unchanged. Actual vendored ExifTool integration separately in a generated fixture. Partial Linux evidence: [synthetic baseline](docs/SP03-synthetic-baseline-and-alternatives.md), 33/33 plus actual ExifTool 12.45 and six generated JPEGs (4 copy/0 repeat). Windows/WSL remain unverified. |
| SP-04 P1 | Critical recheck regressions only, if reproduced | Test only synthetic data and controlled folders; report when a preview is invalidated, not a promise of transaction safety. No automatic move. Depends on SP-03; deferred unless a core stability issue is confirmed. |
| SP-05 P2 | Decide maintenance scope and bundled dependency update | Maintenance-only owner decision confirmed: [baseline and optional comparison](docs/SP03-synthetic-baseline-and-alternatives.md). Clarify license and pinned dependency compatibility/security, retain current vendor until validated. ExifTool + Krokiet only as conditional challenger if core gap confirmed. No new features or installations; no vendor update authorized by this review. |

No real media was inspected, moved, copied, uploaded or deleted. Existing original-project docs and bundled ExifTool remain intact.
