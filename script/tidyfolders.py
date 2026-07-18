#!/usr/bin/env python3
"""
tidyfolders — organize a directory and remove duplicate files, safely.

Safety model:
  * Dry-run by default. Nothing changes until you pass --apply.
  * Duplicates are detected by CONTENT (SHA-256), never by name alone.
  * "Deleted" duplicates are MOVED to a _tidy_trash/ folder, not erased,
    so you can review and restore before emptying it yourself.
  * Hidden and system folders are skipped unless you opt in.

Typical use:
  # 1. See what it WOULD do (no changes), and save a CSV of every duplicate set:
  python3 tidyfolders.py ~/Downloads --organize --dedupe --report

  # 2. Actually do it:
  python3 tidyfolders.py ~/Downloads --organize --dedupe --apply

  # Sort into YYYY/MM folders (by modified date) instead of category folders:
  python3 tidyfolders.py ~/Downloads --by-date --dedupe --apply
"""

import argparse
import csv
import hashlib
import os
import shutil
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

# extension -> category folder
CATEGORIES = {
    "images": {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".tiff", ".webp", ".heic", ".svg"},
    "documents": {".pdf", ".doc", ".docx", ".txt", ".rtf", ".odt", ".md", ".pages"},
    "spreadsheets": {".xls", ".xlsx", ".csv", ".tsv", ".numbers"},
    "presentations": {".ppt", ".pptx", ".key"},
    "audio": {".mp3", ".wav", ".flac", ".aac", ".ogg", ".m4a"},
    "video": {".mp4", ".mov", ".avi", ".mkv", ".webm", ".m4v"},
    "archives": {".zip", ".tar", ".gz", ".rar", ".7z", ".bz2"},
    "code": {".py", ".js", ".ts", ".java", ".c", ".cpp", ".rb", ".go", ".rs", ".sh", ".html", ".css"},
}
TRASH_DIRNAME = "_tidy_trash"
SKIP_DIRS = {".git", ".svn", "node_modules", "__pycache__", TRASH_DIRNAME}


def category_for(ext: str) -> str:
    ext = ext.lower()
    for name, exts in CATEGORIES.items():
        if ext in exts:
            return name
    return "other"


def sha256(path: Path, chunk: int = 1 << 20) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(chunk), b""):
            h.update(block)
    return h.hexdigest()


def iter_files(root: Path, include_hidden: bool):
    for dirpath, dirnames, filenames in os.walk(root):
        # prune dirs in-place so os.walk doesn't descend into them
        dirnames[:] = [
            d for d in dirnames
            if d not in SKIP_DIRS and (include_hidden or not d.startswith("."))
        ]
        for fn in filenames:
            if not include_hidden and fn.startswith("."):
                continue
            yield Path(dirpath) / fn


def pick_keeper(paths):
    """Keep the file with the shortest path; tie-break on oldest mtime then name."""
    return min(paths, key=lambda p: (len(str(p)), p.stat().st_mtime, str(p)))


def unique_dest(dest: Path, reserved: set) -> Path:
    """Return a path that collides with neither an on-disk file nor a
    destination already claimed by an earlier planned move. Suffix (1), (2)...
    `reserved` is updated in place with the chosen path."""
    def taken(p: Path) -> bool:
        return p.exists() or p in reserved
    chosen = dest
    if taken(dest):
        stem, suffix, parent = dest.stem, dest.suffix, dest.parent
        i = 1
        while taken(parent / f"{stem} ({i}){suffix}"):
            i += 1
        chosen = parent / f"{stem} ({i}){suffix}"
    reserved.add(chosen)
    return chosen


def main(argv=None):
    ap = argparse.ArgumentParser(description="Organize a folder and remove duplicate files, safely.")
    ap.add_argument("target", type=Path, help="Folder to tidy.")
    ap.add_argument("--dedupe", action="store_true", help="Move duplicate files to _tidy_trash/.")
    ap.add_argument("--organize", action="store_true", help="Sort files into category subfolders.")
    ap.add_argument("--by-date", action="store_true",
                    help="Organize into YYYY/MM folders by modified date (instead of category).")
    ap.add_argument("--report", action="store_true",
                    help="Write a CSV of every duplicate set to tidyfolders_duplicates.csv.")
    ap.add_argument("--apply", action="store_true", help="Actually make changes (default is dry-run).")
    ap.add_argument("--include-hidden", action="store_true", help="Also process dot-files/dot-folders.")
    args = ap.parse_args(argv)

    # --by-date implies organizing; it just changes the folder scheme.
    if args.by_date:
        args.organize = True

    root = args.target.expanduser().resolve()
    if not root.is_dir():
        print(f"error: {root} is not a directory", file=sys.stderr)
        return 2
    if not (args.dedupe or args.organize):
        print("nothing to do: pass --dedupe and/or --organize", file=sys.stderr)
        return 2

    mode = "APPLY" if args.apply else "DRY-RUN (no changes)"
    print(f"tidyfolders — {mode}\n  target: {root}\n")

    trash = root / TRASH_DIRNAME
    files = [p for p in iter_files(root, args.include_hidden)]
    reserved = set()      # destination paths already claimed by planned moves

    dedupe_actions = []   # (src, dest_in_trash)
    kept_after_dedupe = set(files)

    report_rows = []  # for --report: one row per file in a duplicate set
    if args.dedupe:
        by_hash = defaultdict(list)
        for p in files:
            try:
                by_hash[(p.stat().st_size, sha256(p))].append(p)
            except OSError as e:
                print(f"  skip (unreadable): {p} ({e})")
        dup_groups = 0
        for (size, digest), group in by_hash.items():
            if len(group) < 2:
                continue
            dup_groups += 1
            keeper = pick_keeper(group)
            print(f"  duplicate set ({len(group)} copies), keeping: {keeper.relative_to(root)}")
            for p in group:
                is_keeper = (p == keeper)
                report_rows.append({
                    "sha256": digest, "size_bytes": size,
                    "action": "keep" if is_keeper else "trash",
                    "path": str(p.relative_to(root)),
                })
                if is_keeper:
                    continue
                dest = unique_dest(trash / p.relative_to(root), reserved)
                dedupe_actions.append((p, dest))
                kept_after_dedupe.discard(p)
                print(f"      -> trash: {p.relative_to(root)}")
        if dup_groups == 0:
            print("  no duplicates found.")
        print(f"  duplicate files to trash: {len(dedupe_actions)}")
        if args.report:
            report_path = root / "tidyfolders_duplicates.csv"
            with report_path.open("w", newline="") as f:
                w = csv.DictWriter(f, fieldnames=["sha256", "size_bytes", "action", "path"])
                w.writeheader()
                w.writerows(report_rows)
            print(f"  wrote duplicate report: {report_path} ({len(report_rows)} rows)")
        print()

    organize_actions = []  # (src, dest)
    if args.organize:
        for p in sorted(kept_after_dedupe):
            if args.by_date:
                # YYYY/MM folder based on last-modified time
                dt = datetime.fromtimestamp(p.stat().st_mtime)
                dest_dir = root / f"{dt.year:04d}" / f"{dt.month:02d}"
            else:
                dest_dir = root / category_for(p.suffix)
            # skip if already correctly placed directly under its target folder
            if p.parent == dest_dir:
                continue
            dest = unique_dest(dest_dir / p.name, reserved)
            organize_actions.append((p, dest))
        scheme = "YYYY/MM date folders" if args.by_date else "category folders"
        print(f"  files to organize into {scheme}: {len(organize_actions)}")
        counts = defaultdict(int)
        for _, dest in organize_actions:
            counts[str(dest.parent.relative_to(root))] += 1
        for cat, n in sorted(counts.items()):
            print(f"      {cat}/: {n}")
        print()

    if not args.apply:
        print("dry-run complete. Re-run with --apply to make these changes.")
        return 0

    # apply: dedupe first, then organize
    for src, dest in dedupe_actions:
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(src), str(dest))
    for src, dest in organize_actions:
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(src), str(dest))

    print(f"done. moved {len(dedupe_actions)} duplicate(s) to {trash}")
    print(f"      organized {len(organize_actions)} file(s) into category folders.")
    print(f"\nReview {TRASH_DIRNAME}/ and delete it yourself when you're satisfied.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
