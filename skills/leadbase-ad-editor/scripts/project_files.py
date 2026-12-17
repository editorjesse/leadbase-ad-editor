#!/usr/bin/env python3
"""Verify approved exports and remove only guarded recording working files."""
import argparse
from datetime import datetime, timezone
from fractions import Fraction
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys

SCHEMA = "leadbase-video-project/v1"
EXPORTS = ["01-animated-background.mp4", "02-animated-cutaways.mp4", "03-talking-head.mp4", "04-b-roll.mp4"]


def now():
    return datetime.now(timezone.utc).isoformat()


def canonical(path):
    p = Path(path).expanduser().absolute()
    if p.is_symlink() or p.resolve() != p:
        raise ValueError("Use an exact canonical path without symlink components")
    return p


def save(root, data):
    temp = root / "project.json.tmp"
    with temp.open("x", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
        f.write("\n")
    temp.replace(root / "project.json")


def load(root):
    root = canonical(root)
    marker = root / "project.json"
    if marker.is_symlink() or not marker.is_file():
        raise ValueError("No regular managed project.json at this root")
    data = json.loads(marker.read_text(encoding="utf-8"))
    if data.get("schema") != SCHEMA or data.get("root") != str(root):
        raise ValueError("Project identity/root does not match")
    work = root / "Working Files"
    if work.is_symlink() or (work.exists() and not work.is_dir()):
        raise ValueError("Managed Working Files folder has been replaced")
    return root, data


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def initialize(root, source, delivery_root):
    root = canonical(root)
    delivery_root = canonical(delivery_root)
    source = Path(source).expanduser().resolve(strict=True)
    if not source.is_file():
        raise ValueError("Recording is not a regular file")
    if root == delivery_root or delivery_root in root.parents:
        raise ValueError("Keep the support project outside the main delivery folder")
    raw_dir = canonical(delivery_root / "raw footage")
    target = canonical(raw_dir / source.name)
    original_hash = digest(source)
    if target.exists() and (not target.is_file() or digest(target) != original_hash):
        raise ValueError("A different source already uses this raw-footage filename")
    root.mkdir(parents=True, exist_ok=False)  # Atomic claim; never merge with an older project.
    raw_dir.mkdir(parents=True, exist_ok=True)
    if not target.exists():
        with source.open("rb") as src, target.open("xb") as dst:
            shutil.copyfileobj(src, dst)
        shutil.copystat(source, target)
    if digest(target) != original_hash:
        raise ValueError("Imported raw footage did not match the source")
    (root / "Working Files").mkdir()
    data = {"schema": SCHEMA, "workflow_version": "v" + (Path(__file__).resolve().parents[3] / "VERSION").read_text().strip(), "root": str(root),
            "created_at": now(), "status": "editing", "original": str(target),
            "original_sha256": original_hash, "delivery_root": str(delivery_root),
            "final_export_folder": str(delivery_root / "exports"),
            "expected_exports": EXPORTS, "delivery": {},
            "choices": {"cleanup_authorized": False}}
    save(root, data)
    return {"project": str(root), "original_preserved": str(target),
            "final_export_folder": data["final_export_folder"]}


def intended_styles(data):
    names = data.get("expected_exports")
    if names == EXPORTS:
        return EXPORTS
    request = data.get("choices", {}).get("omit_b_roll_request")
    if (names == EXPORTS[:-1] and isinstance(request, str) and request.strip()
            and EXPORTS[-1] not in data.get("delivery", {})):
        return EXPORTS[:-1]
    raise ValueError("Unexpected export set. Use the project's recorded release and explicit user scope.")


def final_paths(root, data):
    styles = intended_styles(data)
    folder = data.get("final_export_folder")
    if not folder:
        raise ValueError("Record the main project's final_export_folder before sealing")
    folder = canonical(folder)
    work = root / "Working Files"
    if folder == work or work in folder.parents:
        raise ValueError("Approved exports cannot live in disposable Working Files")
    names = data.get("final_filenames", {style: root.name + "-" + style for style in styles})
    if (not isinstance(names, dict) or set(names) != set(styles)
            or len(set(names.values())) != len(styles)
            or any(not isinstance(name, str) or not name or Path(name).name != name
                   or name in {".", ".."} or "/" in name or "\\" in name for name in names.values())):
        raise ValueError("Final filenames must be distinct plain filenames")
    return {style: folder / names[style] for style in styles}


def original_path(root, data):
    value = data.get("original")
    if not value:
        raise ValueError("Missing preserved original path")
    original = canonical(root / value)
    work = root / "Working Files"
    if (not original.is_file() or original == work or work in original.parents
            or digest(original) != data.get("original_sha256")):
        raise ValueError("Preserved original is missing, changed, or disposable")
    return original


def inspect_video(path, ffprobe):
    path = canonical(path)
    if not path.is_file() or path.stat().st_size == 0:
        raise ValueError("Missing/empty final video: " + path.name)
    result = subprocess.run([ffprobe, "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)],
                            capture_output=True, text=True, check=True, timeout=60)
    info = json.loads(result.stdout)
    video = [s for s in info.get("streams", []) if s.get("codec_type") == "video"]
    audio = [s for s in info.get("streams", []) if s.get("codec_type") == "audio"]
    if len(video) != 1 or not audio:
        raise ValueError("Expected one video stream and recorded audio: " + path.name)
    v = video[0]
    duration = float(v.get("duration") or info.get("format", {}).get("duration", 0))
    fps = float(Fraction(v.get("avg_frame_rate", "0/1")))
    if (v.get("width"), v.get("height")) != (1080, 1920):
        raise ValueError("Final output must actually be 1080x1920: " + path.name)
    if v.get("codec_name") != "h264" or audio[0].get("codec_name") != "aac":
        raise ValueError("Expected H.264 video and AAC audio: " + path.name)
    if not all(math.isfinite(x) and x > 0 for x in [duration, fps]):
        raise ValueError("Invalid final duration/frame rate: " + path.name)
    frames = int(v.get("nb_frames", 0))
    if frames and abs(frames - duration * fps) > 2:
        raise ValueError("Inconsistent duration/frame count: " + path.name)
    return {"file": path.name, "path": str(path), "bytes": path.stat().st_size,
            "sha256": digest(path), "duration": duration, "fps": fps,
            "width": v["width"], "height": v["height"]}


def seal(root, ffprobe, approval_text=None, approved_by="User"):
    root, data = load(root)
    original_path(root, data)
    old = data.get("delivery", {})
    if not isinstance(old, dict):
        raise ValueError("Migrate the old delivery list to style-keyed approval records first")
    approval_text = approval_text.strip() if approval_text else None
    delivery = {}
    for style, path in final_paths(root, data).items():
        info = inspect_video(path, ffprobe)
        prior = old.get(style, {})
        review = data.get("review_exports", {}).get(style, {})
        if review.get("sha256") and info["sha256"] != review["sha256"]:
            raise ValueError("Final differs from the current reviewed file: " + style)
        if not approval_text and (not prior.get("approval_text") or not prior.get("approved_by")
                                  or prior.get("sha256") != info["sha256"]):
            raise ValueError("Actual user approval is required for this exact version: " + style)
        entry = dict(prior)
        if approval_text:
            changed = (prior.get("sha256"), prior.get("approval_text"), prior.get("approved_by")) != (
                info["sha256"], approval_text, approved_by)
            if prior.get("approval_text") and changed:
                history = list(data.setdefault("approval_history", {}).get(style, []))
                history.append(prior)
                data["approval_history"][style] = history
            if changed:
                entry.update({"approval_text": approval_text, "approved_by": approved_by,
                              "approval_date": datetime.now(timezone.utc).date().isoformat()})
        entry.update(info)
        delivery[style] = entry
    values = list(delivery.values())
    if max(d["fps"] for d in values) - min(d["fps"] for d in values) > 0.01:
        raise ValueError("The styles use inconsistent frame rates")
    if max(d["duration"] for d in values) - min(d["duration"] for d in values) > 2 / min(d["fps"] for d in values):
        raise ValueError("The styles do not share the same cleaned-speech duration")
    data.update({"delivery": delivery, "sealed_at": now(), "status": "complete"})
    save(root, data)
    return {"status": "complete", "exports": delivery,
            "note": "Structural checks only; review speech, picture, captions, sound and playback separately."}


def verified_finals(root, data):
    delivery = data.get("delivery")
    if not isinstance(delivery, dict) or set(delivery) != set(intended_styles(data)):
        raise ValueError("All intended approved final records are required before cleanup")
    paths = final_paths(root, data)
    for style, path in paths.items():
        entry = delivery[style]
        if (entry.get("path") != str(path) or not entry.get("approval_text")
                or not entry.get("approved_by") or not path.is_file()
                or path.is_symlink() or digest(canonical(path)) != entry.get("sha256")):
            raise ValueError("Approved final changed, is missing, or lacks approval: " + style)
    return list(paths.values())


def cleanup_plan(root):
    root, data = load(root)
    original = original_path(root, data)
    finals = verified_finals(root, data)
    if not data.get("sealed_at") or data.get("status") != "complete":
        raise ValueError("Seal the approved current set before cleanup")
    work = root / "Working Files"
    if work.exists():
        for parent, dirs, files in os.walk(work, followlinks=False):
            if Path(parent).is_mount():
                raise ValueError("Refusing a mount inside Working Files")
            for name in dirs + files:
                p = Path(parent) / name
                if not p.is_symlink() and p.is_mount():
                    raise ValueError("Refusing a mounted working artifact")
    return root, data, {"remove": str(work), "exists": work.exists(),
                        "preserve": [str(original), str(root / "project.json")] + [str(p) for p in finals],
                        "note": "Only Working Files is removed. Preserve Brand, approval records and shared Tools; inspect other disposable copies/caches separately."}


def clean(root, confirmed, approved, stopped):
    root, data, plan = cleanup_plan(root)
    work = root / "Working Files"
    if not approved or not stopped or not data.get("choices", {}).get("cleanup_authorized"):
        raise ValueError("Explicit completion, stopped processes and recorded cleanup authorization are required")
    if canonical(confirmed) != work:
        raise ValueError("Confirm the exact managed Working Files path")
    if Path.cwd() == work or work in Path.cwd().parents:
        raise ValueError("Run cleanup from outside Working Files")
    if work.exists():
        shutil.rmtree(work)  # Unlink child symlinks; never traverse their targets.
    original_path(root, data)
    verified_finals(root, data)
    data.update({"status": "complete", "working_files_removed_at": now()})
    save(root, data)
    return {"removed": str(work), "preserved": plan["preserve"], "status": "complete"}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    subs = p.add_subparsers(dest="command", required=True)
    init = subs.add_parser("init"); init.add_argument("project"); init.add_argument("--source", required=True)
    init.add_argument("--delivery-root", required=True)
    check = subs.add_parser("seal"); check.add_argument("project"); check.add_argument("--ffprobe", default="ffprobe")
    check.add_argument("--approval-text"); check.add_argument("--approved-by", default="User")
    plan = subs.add_parser("plan-cleanup"); plan.add_argument("project")
    remove = subs.add_parser("clean"); remove.add_argument("project"); remove.add_argument("--confirm-work", required=True)
    remove.add_argument("--approved", action="store_true"); remove.add_argument("--processes-stopped", action="store_true")
    a = p.parse_args()
    try:
        if a.command == "init": result = initialize(a.project, a.source, a.delivery_root)
        elif a.command == "seal": result = seal(a.project, a.ffprobe, a.approval_text, a.approved_by)
        elif a.command == "plan-cleanup": result = cleanup_plan(a.project)[2]
        else: result = clean(a.project, a.confirm_work, a.approved, a.processes_stopped)
    except (ValueError, OSError, KeyError, subprocess.SubprocessError, ZeroDivisionError) as exc:
        print(json.dumps({"error": str(exc)}), file=sys.stderr); return 1
    print(json.dumps(result, indent=2)); return 0


if __name__ == "__main__":
    raise SystemExit(main())
