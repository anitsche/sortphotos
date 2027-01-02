# SortPhotos · local maintenance AP backlog

Stand 2027-01-02; reviewed fork baseline `b1fa99e112d92640a2887c8bb970974de5a9ca53`. This is an optional photo-organization utility, not an active service. Changes to personal photo libraries, destructive operations, metadata transfer and upstream changes are outside the current work. Use generated fixtures only; claim one AP per branch/PR and verify source files remain unchanged in previews.

| AP / priority | Outcome | Acceptance / state |
|---|---|---|
| SP-01 | Local dry-run plans and existing collision handling | Implemented: synthetic collision and stub Perl/process tests in repo; no claims about real media, OS-specific libraries or concurrent mutations. |
| SP-02 | Explain why dry-run records do not become operations even in quiet mode | Candidate: deterministic counts for missing dates, hidden and identical content; RED→GREEN, 33/33 synthetic tests (including actual tiny Perl stub process). No change to move/copy rules or real photos. |
| SP-03 P0 | Independently assess current dry-run and copy behavior on Windows and WSL | Synthetic files only, exact branch/revision, date/filter/duplicate case matrix, verify bytes and source unchanged. Actual vendored ExifTool integration separately in a generated fixture. Unclaimed. |
| SP-04 P1 | Review planned operation consistency under recheck | Test only synthetic data and controlled folders; report when a preview is invalidated, not a promise of transaction safety. No automatic move. Depends on SP-03. |
| SP-05 P2 | Decide maintenance scope and bundled dependency update | Owner decides whether the fork remains in use. Review upstream releases/license and compatibility before any dependency change; no vendored code edits in current AP. |

No real media was inspected, moved, copied, uploaded or deleted. Existing original-project docs and bundled ExifTool remain intact.
