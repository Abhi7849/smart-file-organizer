# 🗂️ Smart File Organizer

Organize a messy folder by file type — **safely**. Dry-run by default,
never deletes anything, and every move can be undone.

![Python](https://img.shields.io/badge/Python-3.8%2B-blue) ![License](https://img.shields.io/badge/License-MIT-green)

## ✨ Features

- 📁 Sorts files into Images, Documents, Audio, Video, Code, Archives and more
- 👀 **Dry-run by default** — see the plan before anything moves
- ↩️ **Undo log** — reverse all moves with one command
- 🛡️ Never overwrites: duplicates get `_1`, `_2` suffixes
- 🚫 Never deletes files

## 🚀 Usage

```bash
# Preview only (nothing moves)
python organizer.py ~/Downloads

# Actually organize
python organizer.py ~/Downloads --apply

# Undo everything
python organizer.py ~/Downloads --undo
```

## 📋 Sample output

```
[dry-run] photo.png -> Images/photo.png
[dry-run] notes.txt -> Documents/notes.txt
[dry-run] song.mp3 -> Audio/song.mp3

3 file(s) would be moved (dry-run). Use --apply to move.
```

## 🧪 Tests

```bash
python -m pytest tests/ -q
```

## 📄 License

MIT — free to use and modify.
