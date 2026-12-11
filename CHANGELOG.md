# Changelog

All notable changes to metaex are listed here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and metaex uses
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Security

- Office documents: a file that a relationship of any type (DOCX, XLSX,
  PPTX) or the manifest (ODT, ODS, ODP) pointed to was kept as it was,
  even if metaex doesn't read it, and `verify` said CLEAN. Such files
  (embedded fonts, XML in a namespace Office doesn't write, other binary
  files) are now listed by `show` and are "not checked": the verdict is
  NOT CLEAN.
- ICC color profiles (JPEG, PNG, GIF, WebP): data inside a known tag (a
  white point longer than its value, text after the end of a description,
  extra languages, a characterization target) was kept and never shown. A
  profile is now kept only if every byte of every tag is part of a value
  metaex reads, and every text in it is shown; otherwise `strip` removes
  it.
- WAV stripping refuses extensible formats with unsupported SubFormat GUIDs
  or a valid sample bit count larger than the container bit count.
- SVG stripping removes CSS comment text and XLink roles. It refuses
  language tags with private use, extensions or irregular forms. The
  report shows retained language tags and filter names.
- WebP lossless checks bound prefix-code work and number animation frames in
  a single pass. ZIP type detection checks central-directory size before
  opening the archive.
- `show` and `verify` now find data hidden in the padding of TAR extended
  headers. `verify` could call such an archive CLEAN.
- FLAC: `strip` kept data hidden after the end of a cue sheet's texts and in
  unused seek points, and `verify` called the file CLEAN. It is now shown,
  reported and removed.
- JPEG: data hidden after the values of an image segment (tables, frame and
  scan headers, restart interval) was kept by `strip`, and `verify` called
  the file CLEAN. `show` now warns about it and `strip` refuses the file, as
  JPEG decoders do.
- PNG: the same for data in an IEND chunk and in repeated or oversized PLTE,
  tRNS and acTL chunks.
- WebP: `strip` sets the reserved bits of animation frames and alpha chunks
  to zero; they could hold hidden data.
- Office documents: `strip` kept the names in comments, people and
  properties parts that declare an unusual content type, and in a second
  properties part, and `verify` called the file CLEAN. These parts are now
  recognized by what they hold.
- OpenDocument: `strip` kept the printer name in the settings of embedded
  objects (such as formulas), and `verify` called the file CLEAN.
- OpenDocument: images written into the document's XML, pictures after the
  1000th and damaged pictures were not examined, but `verify` could still
  say CLEAN. They are now "not checked" items, and the verdict is NOT CLEAN.
- ZIP archives: an entry marked as a folder, pipe or device could hold a
  whole file that metaex never examined, and `verify` called the archive
  CLEAN. Such archives are now refused, like TAR archives already were.
- `risk` rated the position and serial number that DJI and Skydio drones
  write in XMP as low, and `show` did not mark them. They are now critical.

### Changed

- Documents with macros (VBA projects in DOCX, XLSX and PPTX; Basic macros
  and scripts in OpenDocument) are now "not checked": macro code often
  holds user names and paths that metaex can't read, so the verdict is NOT
  CLEAN (`verify` exits with 3). The macros are still kept.
- `risk` rates keywords (IPTC and XMP), the owner and web page in the rights
  information, people tagged by photo programs, original file names and
  earlier document IDs as high. They were low, although `show` marked some
  of them as sensitive.
- `risk` rates a file path that names a user (`C:\Users\jane\...`,
  `/home/jane/...`) as critical in images and audio files too, as it did in
  documents and archives.

### Fixed

- A huge `--max-size` (such as `1e308`) is a usage error instead of a Python
  traceback.
- `show` no longer takes minutes on a very long value or on thousands of
  fields with the same name.
- `show` no longer hangs on a PNG with many text chunks of the same name.
- On Windows, `strip --in-place` on a read-only file left a hidden temporary
  file (the cleaned copy) next to it.
- Small crafted files could use gigabytes of memory, because many entries
  pointed at the same bytes: EXIF values (a tiny exposure time also stopped
  metaex with an internal error).
- The same for the texts of an ICC profile.
- The same for property lists in macOS attributes (ZIP and TAR archives).
- Crafted files no longer keep metaex busy for minutes: synchronised lyrics
  with many lines in an ID3 tag.
- The same for XMP with very long element names.
- A TAR archive with an invalid size in a pax header stopped metaex with an
  internal error, and one with many global records could use gigabytes of
  memory.
- A negative thumbnail offset in EXIF data is reported as invalid instead of
  showing other bytes as the thumbnail.
- A comment or change dated at the very start or end of the calendar stopped
  `strip` on Office and OpenDocument files with an internal error.
- `strip` refuses a ZIP archive with a file name too long to write again,
  instead of stopping with an internal error.
- `show` and `risk` no longer take minutes on an audio tag or archive
  comment with a very long word (the search for e-mail addresses).
- A small crafted SVG, Office or OpenDocument file with thousands of XML
  namespaces could use gigabytes of memory, and an SVG with many CDATA
  sections kept metaex busy for minutes.
- Recognizing a large crafted Word, Excel or PowerPoint 97-2003 file no
  longer takes minutes and gigabytes of memory.
- PPTX: `show` numbered hidden slides by their place in an internal list,
  not in the presentation, so it could name the wrong slide.

## [0.1.1] - 2026-11-30

### Security

- `strip` could leave personal data in a cleaned file while `verify` called
  it CLEAN. Now fixed for:
  - SVG: data outside the drawing (unknown elements and attributes, other
    namespaces, text outside text elements) and files without the SVG
    namespace. `strip` keeps only what is drawn.
  - Archives: files inside past the limits (1000 files, 3 levels of
    nesting) or in formats metaex doesn't read, and embedded objects and
    unreadable images in office documents. They are listed as "not
    checked", and the verdict is NOT CLEAN.
  - Data hidden in image or audio data that is copied byte for byte: PNG
    image data too large to check, GIF LZW data, lossless WebP bitstreams,
    the WAV `fmt` chunk, and ICC color profiles with private tags or
    unused bytes. Such data is shown, refused or removed, and `verify`
    reports it.
- `--in-place` is refused for a symbolic link or a file with several hard
  links, whose other names kept the original.
- `--csv` escapes terminal control characters in every cell.
- A crafted FLAC file could keep metaex busy for minutes; a damaged ZIP
  could make every command stop with an internal error.
- Releases: packages are built with build tools pinned by hash, only tags
  on `main` are published, and the unused TestPyPI dry run was removed.

### Fixed

- Output piped into a program that stops reading (`| head`) no longer ends
  with "internal error".
- After `strip --deep`, the verdict no longer suggests `--deep`.
- PNG image data is decompressed once per command.

## [0.1.0] - 2026-11-25

The first release. metaex shows and removes metadata from photos,
documents, audio files and archives, using only the Python standard library
(Python 3.10 or newer, on Windows, Linux and macOS).

### Added

**Commands**

- `metaex show`: every piece of metadata found, section by section, with
  sensitive fields marked; file system information (dates, owner,
  permissions, the Windows "downloaded from the internet" mark) and MD5 and
  SHA-256 hashes; `--structure` lists the file's segments, chunks or
  blocks; `--extract-thumbnail` saves a JPEG's embedded thumbnail.
- `metaex risk`: what the metadata reveals, grouped as critical, high,
  medium and low, with colors on a terminal (`--no-color`, `NO_COLOR`).
- `metaex strip`: writes a cleaned copy (`<name>_clean.<ext>`), never
  overwriting anything by default; `-o`, `--output-dir`, `--overwrite`,
  `--in-place` (after typing `yes`, or with `--yes`), `--rename` (a random
  name), `--fixed-time`, `--paranoid`, `--no-orientation`,
  `--rebuild-image-data`, `--remove-comments` and `--deep`.
- `metaex verify`: checks that a file has no metadata left and, with
  `--original`, that its image, document, audio or archive content matches
  the original. Exit code 3 when it is not clean.
- `metaex formats`: the supported formats, what `strip` removes from each,
  and the formats metaex refuses, with the reason.
- `--json` for every command; `--csv` for `show`, `risk` and `verify`.
- A file type is recognized by its content, not its name, and a name that
  doesn't match the content is pointed out.

**Images**: JPEG, PNG, GIF, WebP and SVG

- Reads EXIF (with GPS and a map link, serial numbers and the embedded
  thumbnail), XMP and Extended XMP, IPTC and Photoshop resources, ICC
  profiles, MPF extra images, comments, PNG text chunks and AI generation
  data (Stable Diffusion, ComfyUI, InvokeAI), Content Credentials, GIF and
  WebP extensions and chunks, SVG `<metadata>`, editor data and local file
  paths, embedded images inside SVG, and data after the end of an image.
- Finds data hidden inside a PNG's compressed image stream;
  `--rebuild-image-data` rebuilds it with identical pixels.
- Strips with a whitelist and never re-encodes the image: the image data is
  copied byte for byte (SVG is written again from the parsed drawing). The
  orientation and the color profile are kept unless you ask
  (`--no-orientation`, `--paranoid`).

**Office documents**: DOCX, XLSX, PPTX (with the macro-enabled and template
variants) and ODT, ODS, ODP

- Reads document, application and custom properties, sensitivity labels,
  SharePoint data, comments and their authors, tracked changes and deleted
  text still in the file, revision IDs, file paths and links, hidden
  content, embedded images and objects, macros, printer settings and the
  thumbnail.
- Strips them by editing only the bytes that hold metadata; comment and
  revision authors become "Author" (`--remove-comments` removes comments);
  embedded images are cleaned like separate images. Warns about tracked
  changes, macros, hidden content and links, which it keeps.

**Audio**: MP3, WAV and FLAC

- Reads ID3v2 (2.2 to 2.4), ID3v1, APE and Lyrics3 tags, RIFF INFO, Broadcast
  WAV `bext`, iXML, axml, Vorbis comments, pictures and cover art (read with
  the image readers), cue points and cue sheets, and data hidden in padding
  or between audio frames.
- Removes every tag and keeps the audio byte for byte; `--paranoid` also
  removes the MP3 Xing/LAME frame, WAV cue points and loops and the FLAC
  cue sheet.

**Archives**: ZIP, TAR, gzip, bzip2 and xz

- Reads entry times, owners, permissions, comments, extended attributes
  (including macOS download records), files the operating system adds
  (`__MACOSX/`, `._` files, `.DS_Store`, `Thumbs.db`, `desktop.ini`), names
  that reveal a user folder, gzip headers, hidden data, and the metadata of
  the files inside (up to 3 levels of archives inside archives).
- Rewrites the archive with neutral headers and keeps every file, its name
  and its contents; `--deep` also cleans the files inside, each with its
  own format's rules.

**Many files and folders**

- `show`, `risk`, `strip` and `verify` accept several files and folders;
  `--recursive` searches subfolders, `--include-hidden` includes hidden
  files. Symbolic links are never followed, and hidden files, version
  control and dependency folders and metaex's own cleaned copies are
  skipped.
- Every file gets an outcome (cleaned, already clean, skipped, refused,
  error; clean or not clean for `verify`); one bad file never stops the
  run, and Ctrl+C stops after the current file.
- A summary after every run, `[i/N]` progress lines and `--quiet`.
- `--csv` writes one row per finding, as UTF-8 with a byte order mark and
  with protection against spreadsheet formulas.

**Safety**

- Unsupported formats are refused, never "cleaned", with the detected type
  and the reason.
- Every cleaned copy is written to a temporary file, verified, and only then
  moved into place; damaged files are refused.
- Every file is treated as untrusted: reads are bounds-checked, sizes,
  counts, nesting and decompression are capped (files over 512 MiB are
  refused; `--max-size` changes that), XML DOCTYPE and entity declarations
  are refused, and nothing is ever extracted to disk.

[Unreleased]: https://github.com/jmendoza167/metadata_extractor/compare/v0.1.1...HEAD
[0.1.1]: https://github.com/jmendoza167/metadata_extractor/releases/tag/v0.1.1
[0.1.0]: https://github.com/jmendoza167/metadata_extractor/releases/tag/v0.1.0
