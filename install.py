"""Install the Leadbase launcher or resolve a verified editor for a project."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import re
import shutil
import sys
import tempfile
from urllib.request import Request, urlopen
from zipfile import ZipFile

REPO = "editorjesse/leadbase-ad-editor"
API = f"https://api.github.com/repos/{REPO}/releases/latest"
ASSET = "leadbase-ad-editor.zip"
TAG = re.compile(r"v[0-9]+\.[0-9]+\.[0-9]+")
ENTRY = "skills/leadbase-ad-editor/SKILL.md"
MAX = 16 * 1024 * 1024
LAUNCHER = """---
name: leadbase-ad-editor
description: Turn one or more talking-head recordings into branded video ads including B-roll. Use for Leadbase ad edits, batches and chat revisions.
---

# Leadbase Video Ad Editor

For a new project, run the adjacent `install.py start` with Python 3.9+ using its absolute path. Use the returned editor path for this whole batch. For revisions use the same path, or pass `start --resume vX.Y.Z` with the exact version saved for that project. Read the returned SKILL.md now and follow its relative links inside that release. Never run the installer again merely to start an edit.

If no video is available, ask for recordings immediately. After receiving them, ask once about optional branding and, only for multiple videos, batch preference. Skip questions already answered. Keep project and brand data outside the installation. A fresh install authorizes update checks for new projects. Explicit user instructions about approval, export and retention take precedence.
"""

def download(url, limit):
    request = Request(url, headers={"User-Agent": "Leadbase-Ad-Editor/1"})
    with urlopen(request, timeout=15) as response:
        if not response.geturl().startswith("https://"):
            raise ValueError("Insecure redirect")
        data = response.read(limit + 1)
    if len(data) > limit:
        raise ValueError("Download exceeds size limit")
    return data


def write_atomic(path, data):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        tmp.write(data)
    Path(tmp.name).replace(path)


def check_tag(tag):
    if not isinstance(tag, str) or not TAG.fullmatch(tag):
        raise ValueError("Invalid release tag")
    return tag


def release_info():
    release = json.loads(download(API, 1024 * 1024))
    tag = check_tag(release["tag_name"])
    if release["draft"] or release["prerelease"]:
        raise ValueError("Unpublished release")
    assets = [a for a in release["assets"] if a["name"] == ASSET]
    if len(assets) != 1:
        raise ValueError("Missing release archive")
    asset = assets[0]
    url = f"https://github.com/{REPO}/releases/download/{tag}/{ASSET}"
    digest = asset.get("digest") or ""
    if asset["browser_download_url"] != url or not re.fullmatch("sha256:[a-f0-9]{64}", digest):
        raise ValueError("Unexpected download URL or missing GitHub checksum")
    return tag, url, digest[7:]


def inspect_archive(data, tag, digest):
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("Archive checksum failed")
    files = {}
    with ZipFile(io.BytesIO(data)) as archive:
        items = archive.infolist()
        if len(items) > 500 or sum(i.file_size for i in items) > MAX:
            raise ValueError("Release too large")
        names = set()
        for item in items:
            name = item.filename
            if name != "VERSION" and not re.fullmatch(r"skills/(?:[A-Za-z0-9_-]+/)+[A-Za-z0-9_-]+\.(md|py|yaml|txt|svg|html|json)", name):
                raise ValueError("Unexpected archive entry")
            if name.lower() in names or ((item.external_attr >> 16) & 0o170000) not in (0, 0o100000):
                raise ValueError("Duplicate entry or link")
            names.add(name.lower())
            files[name] = archive.read(item)
    required = [ENTRY, "skills/leadbase-ad-editor/references/formats.md",
                "skills/leadbase-ad-editor/scripts/project_files.py",
                "skills/member-remotion/SKILL.md", "skills/video-editing-principles/SKILL.md"]
    if any(not files.get(k) for k in required) or files.get("VERSION", b"").strip() != tag[1:].encode():
        raise ValueError("Incomplete or mismatched release")
    return files


def cached(root, tag, expected=None):
    folder = root / "releases" / check_tag(tag)
    digest = (folder / "sha256").read_text().strip()
    if expected and digest != expected:
        raise ValueError("Published version changed in place. Use a new version.")
    files = inspect_archive((folder / ASSET).read_bytes(), tag, digest)
    for name, data in files.items():
        path = folder / name
        if path.resolve() != path or path.read_bytes() != data:
            raise ValueError("Local release changed")
    return folder / ENTRY


def refresh(root):
    tag, url, digest = release_info()
    releases = root / "releases"
    releases.mkdir(parents=True, exist_ok=True)
    folder = releases / tag
    if not folder.exists():
        archive = download(url, MAX)
        files = inspect_archive(archive, tag, digest)
        with tempfile.TemporaryDirectory(dir=releases) as temp:
            stage = Path(temp) / "build"
            stage.mkdir()
            for name, data in files.items():
                path = stage / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(data)
            (stage / "sha256").write_text(digest)
            (stage / ASSET).write_bytes(archive)
            stage.rename(folder)
    entry = cached(root, tag, digest)
    write_atomic(root / "current", tag.encode())
    return entry


def resolve(root, resume=None):
    if resume:
        return cached(root, resume)
    try:
        return refresh(root)
    except Exception as exc:
        if not (root / "current").is_file():
            raise
        print(f"Update unavailable ({exc}). Checking previous release.", file=sys.stderr)
        return cached(root, (root / "current").read_text().strip())


# Recognize the exact launcher shipped before B-roll. Preserve custom launchers.
LEGACY_LAUNCHER_SHA256 = "da241baa961d01f0d3937c0278c0797567b9c133b83c2f3036f459a8e9a451e9"

def is_standard_launcher(marker):
    text = marker.read_text(encoding="utf-8")
    return text == LAUNCHER or hashlib.sha256(text.encode()).hexdigest() == LEGACY_LAUNCHER_SHA256


def install(target):
    marker = target / "SKILL.md"
    if target.is_symlink() or (target.exists() and
            (not marker.is_file() or marker.is_symlink() or not is_standard_launcher(marker))):
        raise ValueError(f"Existing custom installation left intact: {target}")
    target.mkdir(parents=True, exist_ok=True)
    write_atomic(target / "install.py", Path(__file__).read_bytes())
    write_atomic(marker, LAUNCHER.encode())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["install", "start"])
    parser.add_argument("--host", choices=["codex", "claude", "portable"])
    parser.add_argument("--resume", help="Existing project version, for example v1.0.0")
    args = parser.parse_args()
    if args.command == "install" and (not args.host or args.resume):
        parser.error("Installation needs --host and does not accept --resume")
    home = Path.home().resolve()
    root = home / ".leadbase-ad-editor"
    entry = resolve(root, args.resume)
    if args.command == "install":
        base = {"codex": home / ".agents", "claude": home / ".claude", "portable": root}[args.host]
        target = base / "skills" / "leadbase-ad-editor"
        install(target)
        print(f"Installed launcher: {target / 'SKILL.md'}")
    print(f"Editor: {entry}")
    print(f"Support folder: {root / 'data'}")
    print("Read the editor file now and start in this chat. Ask for any missing videos first.")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        sys.exit(f"Leadbase could not start: {error}")
