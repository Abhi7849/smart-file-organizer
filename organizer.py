#!/usr/bin/env python3
"""Smart File Organizer — organize files by extension, safely.

Dry-run by default. Never deletes files. Every real move is written
to an undo log (JSON) so moves can be reversed with --undo.
"""
import argparse
import json
import shutil
import sys
from pathlib import Path

CATEGORIES = {
    "Images": {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp"},
    "Documents": {".pdf", ".doc", ".docx", ".txt", ".md", ".odt", ".rtf"},
    "Spreadsheets": {".xls", ".xlsx", ".csv", ".ods"},
    "Presentations": {".ppt", ".pptx", ".odp"},
    "Audio": {".mp3", ".wav", ".flac", ".ogg", ".m4a"},
    "Video": {".mp4", ".mkv", ".avi", ".mov", ".webm"},
    "Archives": {".zip", ".tar", ".gz", ".rar", ".7z"},
    "Code": {".py", ".c", ".cpp", ".h", ".java", ".js", ".ts", ".html", ".css"},
}
LOG_NAME = ".organizer_undo_log.json"


def category_for(path: Path) -> str:
    ext = path.suffix.lower()
    for name, exts in CATEGORIES.items():
        if ext in exts:
            return name
    return "Others"


def plan_moves(folder: Path):
    """Return list of (source, destination) for files directly in folder."""
    moves = []
    for item in sorted(folder.iterdir()):
        if not item.is_file() or item.name == LOG_NAME:
            continue
        dest_dir = folder / category_for(item)
        dest = dest_dir / item.name
        if dest.exists():
            stem, suffix = item.stem, item.suffix
            counter = 1
            while dest.exists():
                dest = dest_dir / f"{stem}_{counter}{suffix}"
                counter += 1
        moves.append((item, dest))
    return moves


def organize(folder: Path, dry_run: bool = True):
    moves = plan_moves(folder)
    log_entries = []
    for src, dest in moves:
        print(f"{'[dry-run] ' if dry_run else ''}{src.name} -> {dest.parent.name}/{dest.name}")
        if not dry_run:
            dest.parent.mkdir(exist_ok=True)
            shutil.move(str(src), str(dest))
            log_entries.append({"from": str(src), "to": str(dest)})
    if not dry_run and log_entries:
        log_path = folder / LOG_NAME
        existing = []
        if log_path.exists():
            existing = json.loads(log_path.read_text())
        log_path.write_text(json.dumps(existing + log_entries, indent=2))
    return moves


def undo(folder: Path):
    log_path = folder / LOG_NAME
    if not log_path.exists():
        print("No undo log found. Nothing to undo.")
        return 0
    entries = json.loads(log_path.read_text())
    restored = 0
    for entry in reversed(entries):
        src, dest = Path(entry["to"]), Path(entry["from"])
        if src.exists() and not dest.exists():
            shutil.move(str(src), str(dest))
            print(f"Restored {dest.name}")
            restored += 1
    log_path.unlink()
    return restored


def main(argv=None):
    parser = argparse.ArgumentParser(description="Organize files by extension (dry-run by default).")
    parser.add_argument("folder", nargs="?", default=".", help="Folder to organize")
    parser.add_argument("--apply", action="store_true", help="Actually move files (default is dry-run)")
    parser.add_argument("--undo", action="store_true", help="Undo previous moves using the log")
    args = parser.parse_args(argv)
    folder = Path(args.folder).expanduser().resolve()
    if not folder.is_dir():
        print(f"Not a folder: {folder}", file=sys.stderr)
        return 1
    if args.undo:
        undo(folder)
        return 0
    moves = organize(folder, dry_run=not args.apply)
    print(f"\n{len(moves)} file(s) {'would be moved (dry-run). Use --apply to move.' if not args.apply else 'moved. Use --undo to reverse.'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
