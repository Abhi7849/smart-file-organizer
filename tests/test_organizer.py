import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from organizer import category_for, organize, undo, LOG_NAME


def make(folder, name, text="x"):
    p = folder / name
    p.write_text(text)
    return p


def test_categories(tmp_path):
    assert category_for(Path("a.JPG")) == "Images"
    assert category_for(Path("a.pdf")) == "Documents"
    assert category_for(Path("a.mp3")) == "Audio"
    assert category_for(Path("a.py")) == "Code"
    assert category_for(Path("a.xyz")) == "Others"
    assert category_for(Path("noext")) == "Others"


def test_dry_run_moves_nothing(tmp_path):
    make(tmp_path, "photo.png")
    moves = organize(tmp_path, dry_run=True)
    assert len(moves) == 1
    assert (tmp_path / "photo.png").exists()
    assert not (tmp_path / "Images").exists()


def test_apply_moves_and_logs(tmp_path):
    make(tmp_path, "photo.png")
    make(tmp_path, "notes.txt")
    make(tmp_path, "song.mp3")
    organize(tmp_path, dry_run=False)
    assert (tmp_path / "Images" / "photo.png").exists()
    assert (tmp_path / "Documents" / "notes.txt").exists()
    assert (tmp_path / "Audio" / "song.mp3").exists()
    assert (tmp_path / LOG_NAME).exists()


def test_no_overwrite(tmp_path):
    (tmp_path / "Images").mkdir()
    make(tmp_path / "Images", "photo.png", "old")
    make(tmp_path, "photo.png", "new")
    organize(tmp_path, dry_run=False)
    assert (tmp_path / "Images" / "photo.png").read_text() == "old"
    assert (tmp_path / "Images" / "photo_1.png").read_text() == "new"


def test_undo_restores(tmp_path):
    make(tmp_path, "photo.png")
    make(tmp_path, "notes.txt")
    organize(tmp_path, dry_run=False)
    assert undo(tmp_path) == 2
    assert (tmp_path / "photo.png").exists()
    assert (tmp_path / "notes.txt").exists()
    assert not (tmp_path / LOG_NAME).exists()


def test_undo_without_log(tmp_path):
    assert undo(tmp_path) == 0


def test_subfolders_untouched(tmp_path):
    sub = tmp_path / "keep"
    sub.mkdir()
    make(sub, "inner.png")
    moves = organize(tmp_path, dry_run=False)
    assert moves == []
    assert (sub / "inner.png").exists()
