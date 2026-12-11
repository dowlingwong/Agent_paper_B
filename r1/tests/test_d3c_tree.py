"""D.3c tree snapshot tests: symlinked directories, copy integrity and destinations."""
from __future__ import annotations

from pathlib import Path

import pytest

from r1.c3 import d3c_tree as T


def _tree(root: Path) -> Path:
    (root / "real").mkdir(parents=True)
    (root / "real" / "a.txt").write_text("a\n", encoding="utf-8")
    (root / "link").symlink_to("real", target_is_directory=True)
    return root


def test_directory_symlink_is_part_of_the_digest(tmp_path):
    tree = _tree(tmp_path / "tree")
    before, manifest = T.digest(tree)
    assert manifest["files"]["link"] == {"type": "symlink", "target": "real"}
    (tree / "link").unlink()
    (tree / "link").symlink_to("/tmp", target_is_directory=True)
    with pytest.raises(T.D3CTreeError, match="escapes the root"):
        T.digest(tree)
    # A different in-root target changes the digest.
    (tree / "link").unlink()
    (tree / "link").symlink_to("real", target_is_directory=True)
    (tree / "real" / "a.txt").write_text("b\n", encoding="utf-8")
    assert T.digest(tree)[0] != before


def test_copy_tree_refuses_an_existing_destination(tmp_path):
    tree = _tree(tmp_path / "tree")
    target = tmp_path / "copy"
    target.mkdir()
    with pytest.raises(T.D3CTreeError, match="already exists"):
        T.copy_tree(tree, target)


def test_copy_tree_verifies_the_copy(tmp_path):
    tree = _tree(tmp_path / "tree")
    digest, _ = T.copy_tree(tree, tmp_path / "copy")
    assert T.verify(tmp_path / "copy", digest)["files"]["link"]["target"] == "real"
