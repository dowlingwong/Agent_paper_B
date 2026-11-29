import hashlib
import json
import subprocess

import pytest

from paperc import eint_census as census


SMOKE = "docs/r1/authorizations/paperc_eint_census_20261127.md"
DEVELOPMENT = "docs/r1/authorizations/paperc_eint_census_dev_20261129.md"


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args], text=True).strip()


@pytest.fixture
def checkout(tmp_path, monkeypatch):
    root = tmp_path / "launch"
    root.mkdir()
    git(root, "init", "-b", "main", "-q")
    commit = ("-c", "user.name=Fixture", "-c", "user.email=fixture@example.test",
              "commit", "-q", "-m")
    git(root, *commit, "Pin launcher", "--allow-empty")
    head = git(root, "rev-parse", "HEAD")
    for module, path in (
        (census, "paperC/src/paperc/eint_census.py"),
        (census.E, "paperC/src/paperc/eint_batches.py"),
        (census.audit, "r1/c3/audit.py"),
    ):
        monkeypatch.setattr(module, "__file__", str(root / path))

    remote = tmp_path / "remote.git"
    publish = tmp_path / "publish"
    git(tmp_path, "clone", "--bare", "-q", str(root), str(remote))
    git(tmp_path, "clone", "-q", str(remote), str(publish))
    git(root, "remote", "add", "origin", str(remote))
    git(root, "fetch", "-q", "origin")

    def publish_notes(notes, *, fetch=True):
        for path, body in notes.items():
            note = publish / path
            note.parent.mkdir(parents=True, exist_ok=True)
            note.write_text(body)
        git(publish, "add", ".")
        git(publish, *commit, "Publish fixture authorizations")
        git(publish, "push", "-q", "origin", "main")
        if fetch:
            git(root, "fetch", "-q", "origin")

    return root, head, publish_notes


def spec(phase):
    return json.dumps({"phase": phase}).encode()


def note(head, raw, *, approved="true"):
    return (f"task: local/20261127-20\napproved: {approved}\npaper_commit: {head}\n"
            f"spec_sha256: {hashlib.sha256(raw).hexdigest()}\nreview: {'a' * 64}\n")


def test_each_phase_uses_its_own_published_binding(checkout):
    root, head, publish = checkout
    publish({SMOKE: note(head, spec("smoke")), DEVELOPMENT: note(head, spec("development"))})
    for phase in ("smoke", "development"):
        bound, parsed = census._launch_note(root, spec(phase))
        assert bound["paper_commit"] == head
        assert parsed["phase"] == phase


@pytest.mark.parametrize(("phase", "wrong_path"), [("smoke", DEVELOPMENT), ("development", SMOKE)])
def test_a_note_at_the_other_phase_path_does_not_authorize(checkout, phase, wrong_path):
    root, head, publish = checkout
    publish({wrong_path: note(head, spec(phase))})
    with pytest.raises(ValueError, match="is not published"):
        census._launch_note(root, spec(phase))


@pytest.mark.parametrize("phase", ["smoke", "development"])
def test_swapped_digests_refuse_at_the_correct_path(checkout, phase):
    root, head, publish = checkout
    publish({SMOKE: note(head, spec("development")), DEVELOPMENT: note(head, spec("smoke"))})
    with pytest.raises(ValueError, match="does not bind"):
        census._launch_note(root, spec(phase))


@pytest.mark.parametrize(("change", "message"), [
    ("unsigned", "does not bind"),
    ("duplicate", "duplicate addendum field 'spec_sha256'"),
    ("wrong commit", "does not bind"),
    ("stale", "origin/main is stale"),
])
def test_development_retains_publication_and_pin_checks(checkout, change, message):
    root, head, publish = checkout
    raw = spec("development")
    body = note("0" * 40 if change == "wrong commit" else head, raw,
                approved="false" if change == "unsigned" else "true")
    if change == "duplicate":
        body += f"spec_sha256: {hashlib.sha256(raw).hexdigest()}\n"
    publish({DEVELOPMENT: body}, fetch=change != "stale")
    with pytest.raises(ValueError, match=message):
        census._launch_note(root, raw)


@pytest.mark.parametrize("phase", [None, "other", ["development"]])
def test_run_refuses_unknown_phase_before_gpu_or_data(checkout, monkeypatch, phase):
    root, _, _ = checkout

    def unexpected(*args):
        pytest.fail("authorization, GPU or data access for an unknown phase")

    monkeypatch.setattr(census.audit, "_published_bytes", unexpected)
    monkeypatch.setattr(census.torch.cuda, "device_count", unexpected)
    monkeypatch.setattr(census.E, "verify_data", unexpected)
    with pytest.raises(ValueError, match="unknown E-INT phase"):
        census.run(root, root / "data", root / "out", spec(phase), "baseline", 61005)
    assert not (root / "out").exists()
