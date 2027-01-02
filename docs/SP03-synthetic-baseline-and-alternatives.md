# SP-03 / SP-05 · Synthetic baseline and replacement candidates

Checked 2027-01-02. Scope: locally generated photographs only, no user media, no uploads, no destructive operations or third-party installation.

## Evidence at the exact baseline

- Repository: anitsche/sortphotos, detached master commit 903db6c1c7ec1a7c3433c8287adb7738e7d24421; clean tree before/after.
- Linux x86_64 kernel 6.18.64, Python 3.12.16, Perl 5.40.1, Pillow 13.0.0 already installed.
- Actual repository-bundled ExifTool 12.45 (2022-09-16); no substitute or stub for the six-JPEG integration run.
- SHA-256 src/sortphotos.py: 8eaac32feea82708a4d3ee15ace54108d2fdf883942875b275b97a080f6d6e49
- SHA-256 src/Image-ExifTool/exiftool: fdb9427af4f88868025bc20ba103737c1f5be678ab3fb945febac8ad24f74fea
- Repository unit tests: 33/33 passed (including existing metadata and stub Perl/process tests).

| Integration action | Outcome |
|---|---|
| Preview, recursive, copy, explicit EXIF:DateTimeOriginal, YYYY/MM | Exit 0; 4 planned from 6; 1 missing date, 1 identical; no output directory created |
| Copy of same synthetic sources | Exit 0; exactly four byte-identical copies; collision suffix _1; non-ASCII name preserved |
| Re-preview of same input/output | Exit 0; 0 plans, 1 missing date, 5 identical; output unchanged |
| Source integrity | All six SHA-256 values unchanged for every step |
| Global deduplication | Not provided: identical bytes at a different filename remain copied |

Observed fixture SHA-256 values (exact bytes may vary with Pillow/JPEG implementation):
- a/same.jpg, b/same.jpg and different-name.jpg: 926f9a60531ba9410e8b394c21ef5c98f5bb9f48d238629e2da09564e41a1ce1
- c/same.jpg: a23bf7597aac12a87e051caba2b79b49f6c2ca43aded2f3e72897208ec1abf17
- undated.jpg: 81c0bbc35cb2eadccf06bcdce1ccef5e1fccf338170f7b2e949be18d431f526b
- ü.jpg: 4116a5bb1fe6b7325704c5a753a50f17ff7d712c0df4de8eed58cebe12c0abaf

Target paths: 2020/03/different-name.jpg, 2020/03/same.jpg, 2020/03/same_1.jpg and 2021/04/ü.jpg. The two distinct same.jpg payloads are preserved; their order is not assumed to be platform-independent.

**Not verified:** Windows/WSL, genuine private media, videos/HEIC, cloud placeholders, large collections, live photos/sidecars, filesystem concurrency. SP-03 is now partly evidenced, not closed. A plan is an observed snapshot, not an atomic reservation. No real data involved.

## Reproduce the baseline

Run the following only from a reviewed isolated checkout, with Python/Pillow/Perl already available. It generates all assets itself in a fresh temporary directory. No source path is accepted from a user; no real media is required. The fixture directory is intentionally retained for independent inspection.

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -q
python3 - <<'PY'
import sys, pathlib, hashlib, subprocess, shutil, tempfile
from PIL import Image
repo = pathlib.Path.cwd().resolve()
p = pathlib.Path(tempfile.mkdtemp(prefix="sortphotos-synthetic-"))
src, dst = p / "source", p / "output"
src.mkdir()
for d in ["a", "b", "c"]:
    (src / d).mkdir()
def jpeg(path, color, date):
    exif = Image.Exif()
    if date:
        exif[36867] = date
    Image.new("RGB", (16, 16), color).save(path, exif=exif)
def manifest(d):
    if not d.exists():
        return {}
    return {str(f.relative_to(d)): hashlib.sha256(f.read_bytes()).hexdigest()
            for f in d.rglob("*") if f.is_file()}
jpeg(src / "a/same.jpg", "red", "2020:03:04 12:08:00")
shutil.copy2(src / "a/same.jpg", src / "b/same.jpg")
jpeg(src / "c/same.jpg", "blue", "2020:03:04 12:08:00")
shutil.copy2(src / "a/same.jpg", src / "different-name.jpg")
jpeg(src / "undated.jpg", "yellow", None)
jpeg(src / "ü.jpg", "green", "2021:04:05 12:08:00")
before = manifest(src)
base = [sys.executable, str(repo / "src/sortphotos.py"), str(src), str(dst),
        "--recursive", "--copy", "--use-only-tags", "EXIF:DateTimeOriginal",
        "--sort", "%Y/%m"]
for mode in ["preview", "copy", "repreview"]:
    previous_target = manifest(dst)
    result = subprocess.run(base + (["--test"] if mode != "copy" else []),
                            capture_output=True, text=True, timeout=30)
    print(mode, "rc", result.returncode, result.stdout, result.stderr)
    assert result.returncode == 0 and manifest(src) == before
    if mode != "copy":
        assert manifest(dst) == previous_target
    if mode == "preview":
        assert not dst.exists()
        assert "4 planned file operation(s)" in result.stdout
        assert "no valid date=1; hidden=0; identical=1" in result.stdout
    if mode == "copy":
        assert len(manifest(dst)) == 4
        assert set(manifest(dst).values()) <= set(before.values())
    if mode == "repreview":
        assert "0 planned file operation(s)" in result.stdout
assert len(before) == 6
print("Fixture directory:", p)
print("Source SHA-256:", before)
print("Target SHA-256:", manifest(dst))
PY
```

The above is a portable rendition of the executed test, with two extra preview-output assertions. Execute in Linux/WSL only as written; Windows PowerShell requires a separate shell wrapper. Never remove real sources.

## Maintenance/replacement selection

The fork is a transparent baseline, but the upstream clayuy/sortphotos last push was 2022-09-29. setup.py declares MIT, while GitHub repository metadata reports no license and no top-level LICENSE file was found. Verify upstream licensing before reuse/redistribution. The default CLI moves files, and by default chooses the oldest parseable timestamp across returned groups; the explicit date-tag policy above avoids file timestamps winning. No automatic move is approved.

| Candidate | Dates/organization | Preview/copy/duplicates | Local/maintenance |
|---|---|---|---|
| Current [ExifTool](https://github.com/exiftool/exiftool) | Explicit date tag and format selection, broad image/video metadata | TestName preview supports paths; copy can be forced; collision suffix; not a global hash-dedup tool | CLI Windows and Linux; last push 2026-12-30; official Changes reports production 13.68, development 13.72; README says Perl Artistic/GPL |
| [Krokiet / Czkawka](https://github.com/qarmin/czkawka) | Not a date-based organizer | Exact file hashes and perceptual similarity candidate groups; use report/review only, never automatic deletion | Local Rust GUI/CLI Windows/Linux; 12.0.2 Sept 2026, deprecated GTK frontend replaced by Krokiet; last push 2026-12-31. GitHub license metadata NOASSERTION; inspect actual license terms before redistribution. Verify HEIC support in chosen Windows build |
| [digiKam](https://www.digikam.org/) | EXIF date-based import subalbums, renaming, album/catalog workflows | Duplicate/similarity review; not a guaranteed manifest-based transactional copy | Open-source GUI, current docs 9.2.0, Windows/Linux/macOS; signed releases. Disable metadata writing, external/cloud features and face indexing for isolated evaluation unless separately agreed |
| [Phockup](https://github.com/ivandokov/phockup) | Explicit ordered timestamp fields and date folder formats | Dry-run, copying/moving, unknown-date folder; refresh collision/dedup evidence before use | MIT Python CLI with ExifTool dependency Windows/Linux; GitHub last push 2024-05-06, no release listing confirmed; not the modernization favorite |

Official documentation (reviewed 2027-01-02):
- [ExifTool filename/directory behavior](https://github.com/exiftool/exiftool/blob/master/html/filename.html), [ExifTool version history](https://github.com/exiftool/exiftool/blob/master/Changes)
- [Czkawka releases](https://github.com/qarmin/czkawka/releases), [Czkawka CLI](https://github.com/qarmin/czkawka/blob/master/czkawka_cli/README.md)
- [digiKam import](https://docs.digikam.org/en/import_tools/advanced_import.html), [digiKam similarity](https://docs.digikam.org/en/left_sidebar/similarity_view.html), [digiKam download](https://www.digikam.org/download/)
- [Phockup README](https://github.com/ivandokov/phockup)

## Maintenance-only decision (owner, 2027-01-02)

DigiKam is already installed and is the primary photo-management solution. Keep SortPhotos as a stable alternative, not a proactive development or replacement project. Preserve existing behavior; prioritize license clarification, pinned dependency compatibility/security updates, the missing Windows/WSL synthetic stability check, and critical regression fixes. No new feature development unless a core workflow is demonstrably missing. Do not update the bundled ExifTool until compatibility, license and synthetic safety are verified. No software installed or vendor changes made by this review.

Conditional comparison, only if a real core gap is confirmed: current pinned ExifTool + Krokiet/Czkawka are possible separate challenger tools. The following matrix is a reference for that scenario, not an active implementation plan or feature-round backlog. Windows/WSL stability of the existing fork remains the immediate outstanding test.
1. Repeat the six-JPEG date/copy/collision/idempotence suite across Linux/WSL/native Windows, logging OS, binary version, exact digest and fixture hashes.
2. Add generated JPEG with competing EXIF/XMP/file dates, timezone crossing midnight, missing date, corrupt data; verify nominated date precedence or explicit unknown, no silent fallback.
3. Add generated video/HEIC where available and paired sidecar/Live Photo fixtures, report unsupported rather than assume.
4. Add same-content different-name, re-encoded similar image, same-name different content, Unicode and case, hidden files/link directories; separately report exact duplicates vs similarity candidates. No auto-delete, no hardlink substitution.
5. Produce only a reviewable source-to-target manifest with reasons, preview counts, exact hashes and fail-closed output collisions. Recheck before copying to separate isolated output; output bytes equal source and all original bytes remain unchanged. Repeat yields zero new operations or explicit justified behavior.
6. If separately requested because of a verified core gap, compare setup burden, supported formats, privacy/offline behavior, reproducibility, runtime and memory on the same fixtures, not a subjective score. Obtain review/authorization before any actual photo-library use.

No real photos, credential access, remote sync, uploads, changes to shared folders, installs, merge, or CI dispatch.
