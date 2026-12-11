# metaex

[![tests](https://github.com/jmendoza167/metadata_extractor/actions/workflows/tests.yml/badge.svg)](https://github.com/jmendoza167/metadata_extractor/actions/workflows/tests.yml)
[![PyPI](https://img.shields.io/pypi/v/metaex)](https://pypi.org/project/metaex/)
[![Python](https://img.shields.io/pypi/pyversions/metaex)](https://pypi.org/project/metaex/)

**metaex** shows and removes metadata from photos, documents, audio files
and archives before you share them. Files often carry GPS coordinates,
camera or phone serial numbers, author names and accounts, file paths,
dates, edit history with deleted text, and thumbnails of uncropped images.
metaex shows what a file reveals, writes a cleaned copy, and checks that
the copy is clean and matches the original.

Command-line program for Windows, Linux and macOS, written in Python 3.10+
using only the standard library.

## How metaex cleans

- **Whitelist.** Keeps only what the format needs to show or play the file
  and drops everything else, including unrecognized data.
- **No quality loss.** Images, unchanged document parts and audio frames
  are copied byte for byte without re-encoding (SVG is re-written as text;
  see [FORMATS.md](https://github.com/jmendoza167/metadata_extractor/blob/main/FORMATS.md)).
- **Verified and safe.** The cleaned copy (`<name>_clean.<ext>`) is written
  to a temporary file and verified before it is saved; originals stay
  untouched unless `--in-place` is used, and damaged or unsupported files
  are refused.
- **Untrusted-file safety.** No network access, nothing extracted to disk,
  and bounded sizes and nesting — see
  [SECURITY.md](https://github.com/jmendoza167/metadata_extractor/blob/main/SECURITY.md).

## Supported formats

| Kind | Formats |
|------|---------|
| Images | JPEG, PNG, GIF, WebP, SVG |
| Office documents | DOCX, XLSX, PPTX (and .docm, .xlsm, .pptm, templates); ODT, ODS, ODP |
| Audio | MP3, WAV, FLAC |
| Archives | ZIP, TAR, gzip, bzip2, xz (.tar.gz, .tgz, .tar.bz2, .tar.xz, ...) |

`show`, `risk`, `strip` and `verify` work on all of them; all other
formats are refused. See
[FORMATS.md](https://github.com/jmendoza167/metadata_extractor/blob/main/FORMATS.md)
for per-format details and limits, or run `metaex formats`.

## Install

```
pip install metaex
```

Or `pipx install metaex` to isolate it. Check with `metaex --version`.

## Quick start

```
metaex risk photo.jpg                                # what the file reveals
metaex strip photo.jpg                               # write photo_clean.jpg
metaex verify photo_clean.jpg --original photo.jpg   # check the cleaned copy
metaex show photo.jpg                                # every field, in detail
metaex formats                                       # supported formats
```

Every command also accepts multiple files and folders (see
[Many files and folders](#many-files-and-folders)); run
`metaex <command> --help` for all options. Examples below show real
output on the synthetic
[test samples](https://github.com/jmendoza167/metadata_extractor/blob/main/tests/samples/SAMPLES.md)
(long lists shortened with `...`).

### risk: what does this file reveal?

```
$ metaex risk photo.jpg
metaex risk: photo.jpg
20 critical, 19 high, 8 medium, 26 low

Notes:
  ! embedded thumbnail may show the original, uncropped image
  ! Photoshop thumbnail present: it may show an earlier, uncropped or unedited version of the image

CRITICAL (20)
  EXIF: BodySerialNumber                    SN-0001
  GPS: Coordinates                          48.858367, 2.294481
  GPS: Latitude                             48.858367
  GPS: Longitude                            2.294481
  GPS: OpenStreetMap                        https://www.openstreetmap.org/?mlat=48.858367&mlon=2.294481#map=16/48.858367/...
  GPS: Google Maps                          https://www.google.com/maps?q=48.858367,2.294481
  GPS: Altitude                             35.0 m above sea level
  Thumbnail: Embedded thumbnail             JPEG, 123 bytes
  ...

HIGH (19)
  EXIF: Make                                ExampleCam
  EXIF: Model                               Model X
  EXIF: DateTimeOriginal                    2024-05-01T14:30:00+02:00
  XMP: dc:creator                           Jane Doe
  IPTC: City                                Paris
  ...

MEDIUM (8)
  EXIF: ExposureTime                        1/250 s
  ICC profile: Device manufacturer          ACME
  ...

LOW (26)
  ...

Run "metaex strip photo.jpg" to remove these.
```

**Critical** findings identify you or a place (GPS, serials, names,
accounts, paths, thumbnails, deleted text, hidden data); **high**
describe your devices, dates, software, keywords, comments or edit
history;
**medium** and **low** are technical details. Turn colors off with
`--no-color` or `NO_COLOR`.

### strip: write a cleaned copy

```
$ metaex strip photo.jpg
metaex strip: photo.jpg
Wrote photo_clean.jpg (1.2 KiB; original 5.0 KiB)

Removed:
  Camera and owner                3 fields: Make, Model, BodySerialNumber
  Camera settings and other EXIF  6 fields: Orientation, ExposureTime, FNumber, ISOSpeedRatings, ...
  Software                        1 field: Software
  Dates                           3 fields: DateTime, DateTimeOriginal, OffsetTimeOriginal
  GPS location                    8 fields: Coordinates, Latitude, Longitude, OpenStreetMap, ...
  Thumbnail                       4 fields: Embedded thumbnail, Dimensions, Compression, 0x040C Photoshop thumbnail
  XMP                             26 fields: XMP packet, xmp:CreatorTool, xmpMM:DocumentID, xmpMM:OriginalDocumentID, ...
  IPTC                            4 fields: CodedCharacterSet, By-line, City, Keywords
  Photoshop resources             1 field: 0x0404 IPTC-NAA record
  Extra images (MPF)              123 B
  Comments                        1 field: Comment 1
  Other APP segments              1 field: APP12 "Ducky"
  Data after end of image         138 B

Kept by design:
  ICC profile: kept so colors stay correct (description: "Test RGB profile")
  JFIF: Version = 1.02, Density = 72 x 72 dpi
  Adobe: DCT encode version = 100, Color transform = YCbCr
  Warning: ICC profile names a device (ACME X100); use --paranoid to remove it (colors may shift)

Verification: CLEAN
  Image data unchanged (SHA-256 cbe659a3289989ba9faef835d6493ac530fbf3957ae2cae412e32b2f4308c4cb)

File timestamps: new (not copied from the original)
Windows Zone.Identifier stream: none (no download origin attached)
```

"Kept by design" preserves data needed for appearance or playback (here,
the color profile); `--paranoid` removes that too. Documents work the
same way and warn loudly about what metaex cannot fix:

```
$ metaex strip letter.docx
metaex strip: letter.docx
Wrote letter_clean.docx (9.3 KiB; original 20.9 KiB)

*** WARNING ***
the document still contains tracked changes, and 14 characters of DELETED TEXT are still stored in the file, where anyone can read them. Accept or reject all changes in Word (Review > Accept > Accept All Changes) or LibreOffice (Edit > Track Changes > Accept All), save, and run metaex again.

Removed:
  Document properties             15 fields: Title, Subject, Author, Keywords, ...
  Application properties          20 fields: Template, Total editing time (minutes), Pages, Words, ...
  Comment authors and dates       4 fields: Comment authors "Jane Doe" (replaced with "Author"), Comment author initials, Comment dates, Comment dates (UTC)
  Revision authors and dates      2 fields: Revision authors "Jane Doe, John Example" (replaced with "Author"), Revision dates
  Local file paths                1 field: Attached template (word/settings.xml)
  GPS location                    8 fields: Coordinates, Latitude, Longitude, OpenStreetMap, ...
  Printer settings                1 field: word/printerSettings/printerSettings1.bin
  ...

Kept by design:
  Comments: Comments = 1, Comment authors = Author
  Hidden content: Hidden text (runs) = 1, Hidden text = Secret note to self, ...
  External links: Hyperlink (word/document.xml) = https://example.com/flat
  Warning: kept 1 comment(s) (their authors are now "Author"); use --remove-comments to remove them
  ...

Verification: CLEAN
  Document content unchanged (SHA-256 c8445705967bf84f23ebff4e32cda57f3bcddbe09bd70cb7f6d12bf1adc0e348)
...
```

Options for `strip`:

| Option | What it does |
|--------|--------------|
| `-o FILE` | output path (single file only) |
| `--output-dir DIR` | write cleaned copies into `DIR` with original names |
| `--overwrite` | replace existing cleaned copies (never originals) |
| `--in-place` | replace originals (prompts for `yes` unless `--yes`; refused on symlinks and files with multiple hard links) |
| `--rename` | give the copy a random name, like `img_8f3a2c1d.jpg` |
| `--paranoid` | also strip color profiles, MP3 encoder frame, WAV cue points, FLAC cue sheet, SVG title and description |
| `--no-orientation` | don't keep EXIF image orientation |
| `--remove-comments` | Office documents: delete comments instead of renaming authors to `"Author"` |
| `--deep` | archives: also strip files inside |
| `--rebuild-image-data` | PNG: recompress image data to drop hidden bytes (pixels stay identical) |
| `--fixed-time` | set the copy's modified time to 2000-01-01 |

### verify: check a cleaned file

```
$ metaex verify photo_clean.jpg --original photo.jpg
metaex verify: photo_clean.jpg
Result: CLEAN

Kept by design:
  ICC profile: Size = 244 bytes
  ICC profile: Device manufacturer = ACME
  ICC profile: Device model = X100
  ...

Image data: matches the original (SHA-256 cbe659a3289989ba9faef835d6493ac530fbf3957ae2cae412e32b2f4308c4cb)
```

Works on files cleaned by any program; `--original` also checks that
image, drawing, document, audio or archive content matches. On an
uncleaned file it lists what remains:

```
$ metaex verify photo.jpg
metaex verify: photo.jpg
Result: NOT CLEAN

Leftovers (74):
  EXIF: Make = ExampleCam
  EXIF: Model = Model X
  ...
```

### show: every field

`metaex show photo.jpg` prints every field section by section (`*` marks
sensitive fields), file system info (dates, size, owner, Windows download
mark) and hashes. Use `--structure` for segments, chunks or blocks, or
`--extract-thumbnail OUT` to save a JPEG's embedded thumbnail.

## Many files and folders

`show`, `risk`, `strip` and `verify` accept multiple files and folders:

```
metaex risk photos --recursive --quiet                 # what a whole folder reveals
metaex strip photos --recursive --output-dir clean     # cleaned copies in another folder
metaex verify clean --original photos --recursive      # check them all
metaex risk photos --recursive --csv > findings.csv    # every finding, for a spreadsheet
metaex strip a.jpg b.png report.docx                   # a_clean.jpg, b_clean.png, ...
```

Real output (on Windows, paths use `\`):

```
$ metaex strip photos --recursive --output-dir clean
[1/6] cleaned: photos/2024/beach.jpg -> clean/2024/beach.jpg
  Warning: ICC profile names a device (ACME X100); use --paranoid to remove it (colors may shift)
[2/6] cleaned: photos/2024/report.docx -> clean/2024/report.docx
  Warning: *** the document still contains tracked changes, and 14 characters of DELETED TEXT are still stored in the file, where anyone can read them. ...
  Warning: kept 1 comment(s) (their authors are now "Author"); use --remove-comments to remove them
  ...
[3/6] cleaned: photos/gps_camera.jpg -> clean/gps_camera.jpg
[4/6] skipped: photos/notes.txt: unsupported format (detected type: unknown)
[5/6] already clean: photos/orientation_6.jpg -> clean/orientation_6.jpg
[6/6] refused: photos/truncated.jpg: missing end-of-image (EOI) marker; the file may be truncated; no file written

Summary: 7 entries
  cleaned        3
  already clean  1
  skipped        2
  refused        1
  error          0

By format:
  DOCX        1 (1 cleaned)
  JPEG        4 (2 cleaned, 1 already clean, 1 refused)
  unknown     1 (1 skipped)
  (not read)  1 (1 skipped)

Refused (1):
  photos/truncated.jpg: missing end-of-image (EOI) marker; the file may be truncated; no file written

Skipped (2):
  photos/.DS_Store: hidden (use --include-hidden to include it)
  photos/notes.txt: unsupported format (detected type: unknown)

Run "metaex formats" to see the supported formats.
```

```
$ metaex risk photos --recursive --quiet
Summary: 7 entries
  examined  5
  skipped   2
  refused   0
  error     0

Findings in the examined files:
  critical  63 (in 4 files)
  high      95 (in 4 files)
  medium    30 (in 4 files)
  low       75 (in 5 files)

Files with critical findings (4):
  photos/2024/beach.jpg: 20 critical
  photos/2024/report.docx: 19 critical
  photos/gps_camera.jpg: 12 critical
  photos/truncated.jpg: 12 critical
...
```

- **File discovery.** Named files are always processed; folders search
  one level deep (`-r`/`--recursive` for subfolders). Skipped and counted
  in the summary: hidden files (unless `--include-hidden`), `.git`,
  `node_modules`, virtual environments, symbolic links (never followed),
  `*_clean.*` copies, `--output-dir`, and unsupported formats. Processed in
  sorted path order.
- **Destinations.** Copies go next to originals, or under
  `--output-dir DIR` preserving folder structure. Existing copies are
  skipped unless `--overwrite` is passed; `--in-place` asks once per run.
- **Errors don't stop a run.** Outcomes are `cleaned`, `already clean`,
  `skipped`, `refused`, `error` (`clean`/`not clean` for `verify`;
  `examined` for `show` and `risk`). Ctrl+C finishes the current file and
  prints the summary. Use `-q`/`--quiet` for summary and failures only.
- **Folder verification.** `metaex verify clean --original photos -r`
  pairs files by path (`photo_clean.jpg` also pairs with `photo.jpg`) and
  lists unpaired files.

## Exit codes

| Code | Meaning |
|------|---------|
| 0 | success: examined, cleaned, or verified clean |
| 1 | error, refused file (damaged, oversized, unsafe, or unsupported for `strip`/`verify`), or interrupted |
| 2 | wrong command-line options |
| 3 | `verify` found remaining metadata or content differing from `--original` |

With multiple files: `1` if any file was refused or failed, else `3` if
`verify` found an unclean file, else `0`.

## JSON and CSV

`--json` prints the result as JSON (one object for a single file, or every
file with its outcome plus the summary for several).

`--csv` (`show`, `risk`, `verify`) outputs UTF-8 with BOM (`path`,
`format`, `section`, `field`, `value`, `risk level`) for Excel. Leading
`=`, `+`, `-`, `@`, tab or carriage return characters are prefixed with `'`
to block formula injection; in batch mode, progress and summary go to
stderr so stdout stays valid CSV.

## Limitations

Removing metadata does not make a file anonymous. What metaex does **not**
remove or detect:

- **Visible content.** Faces, street signs, screens and reflections in
  photos; document text, cells, headers, slides and **speaker notes**;
  **text inside an image**; voices and background sounds. Text hidden in
  plain sight (white on white, behind an image, under a "redaction" box)
  and hidden text, sheets or slides also stay (metaex warns about hidden
  text, sheets and slides).
- **Deleted text in tracked changes.** Documents with tracked changes still
  store deleted text. metaex warns loudly, but you must accept or reject
  changes in Word or LibreOffice, save, and run metaex again.
- **Macros and embedded objects.** Kept unchanged in Office documents
  (they can hold names and paths). Because metaex can't inspect macros,
  embedded objects, unreadable images or other unread files (such as
  embedded fonts), `strip` and `verify` list them as "not checked" and
  report NOT CLEAN.
- **Data hidden inside the content.** metaex never decodes pixels or
  audio, so steganography, watermarks and camera sensor noise patterns are
  not found. Copied byte for byte and unchecked: JPEG compressed scan
  data (e.g. bytes just before the end-of-image marker), MP3 frame
  unused/ancillary bits, lossy WebP (VP8) bitstreams, image pixels, and
  audio between the first and last FLAC frame. Hidden data *around* the
  content is detected — trailing bytes, padding, between MP3 frames, PNG
  compressed streams, after GIF LZW end codes or lossless WebP bitstreams
  — and `strip` removes it or refuses if removal requires re-encoding.
- **Software traces.** Kept JPEG quantization tables and ZIP compressed
  entry bytes can hint at the camera or program that made them.
- **Names of files in archives.** Entry names and order stay intact and
  can reveal people, projects or user folders (metaex warns on user
  folders). Without `--deep`, inner files keep their metadata; with
  `--deep`, unread formats (PDF, plain text, ...) stay unchanged. Unread
  files, or archives past 3 levels or 1000 files, say NOT CLEAN.
- **Formats metaex refuses.** PDF, HEIC, TIFF, video, legacy Office
  (`.doc`, `.xls`, `.ppt`), password-protected documents and the rest
  listed by `metaex formats` are refused with nothing written.
- **Metadata added on upload.** Websites, apps and messaging services
  record their own data (account, IP, upload time) and may re-tag copies;
  metaex can only clean before a file leaves your computer.
- **File system metadata.** Dates, owner, permissions, Windows download
  marks (`Zone.Identifier`), macOS extended attributes, backups, cloud
  sync, thumbnail caches and older versions live outside the file; the
  original keeps everything until you delete it.

Per-format limits are listed in
[FORMATS.md](https://github.com/jmendoza167/metadata_extractor/blob/main/FORMATS.md).

## More

- [FORMATS.md](https://github.com/jmendoza167/metadata_extractor/blob/main/FORMATS.md) — what metaex does with each format
- [SECURITY.md](https://github.com/jmendoza167/metadata_extractor/blob/main/SECURITY.md) — threat model and private vulnerability reporting
- [CHANGELOG.md](https://github.com/jmendoza167/metadata_extractor/blob/main/CHANGELOG.md) — what changed in each version
- [Issues](https://github.com/jmendoza167/metadata_extractor/issues) — bug reports and questions (never attach a personal file; use made-up data)

## License

MIT. See [LICENSE](https://github.com/jmendoza167/metadata_extractor/blob/main/LICENSE).
