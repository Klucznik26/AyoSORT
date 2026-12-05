# Automatic image sorting

Six modes operate on the complete loaded collection without consuming the manual
quality-classification queue. Output is copied into `SORT/Automatic/<mode>/<bucket>`.
Directory identifiers are stable ASCII (not translated), while UI labels are
localized for all 49 languages. Each run has its own undo group; copies never
overwrite existing files. A failed run leaves its successful copies undoable.
Undo checks all recorded copies before removing any, refuses modified files,
and leaves directories intact. The journal is saved after every successful copy;
as with manual sorting, a crash between publication and the journal update can
leave an unrecorded copy. Undo history is scoped to the currently loaded session
and its valid destination roots.

Aspect ratio tolerance: 1% relative error, including reciprocal portrait ratios.
File size: decimal MB, nonoverlapping thresholds at 1, 5 and 10 MB.
EXIF orientation is respected. Transparency is inspected across frames, not
inferred merely from alpha-channel presence. Animation excludes multipage TIFF
and ICO. Unsupported or unreadable image metadata is grouped as Unknown;
format detection depends on installed Pillow codecs (including optional AVIF).
Auto mode uses the existing background worker pattern and status-bar progress.
Closing the window while copying is blocked. No deletion of source images.
