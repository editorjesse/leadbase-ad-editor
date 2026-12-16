"""Build the member archive from the public skill sources only."""
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import hashlib
import install

ROOT = Path(__file__).resolve().parent


def build(out):
    out.mkdir(parents=True, exist_ok=True)
    target = out / install.ASSET
    tag = install.check_tag("v" + (ROOT / "VERSION").read_text().strip())
    with ZipFile(target, "w") as z:
        for p in [ROOT / "VERSION", *sorted((ROOT / "skills").rglob("*"))]:
            if p.is_symlink():
                raise ValueError(f"Unexpected link {p}")
            if not p.is_file() or "__pycache__" in p.parts or p.name == ".DS_Store":
                continue
            z.writestr(ZipInfo(p.relative_to(ROOT).as_posix()), p.read_bytes(), compress_type=ZIP_DEFLATED)
    data = target.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    files = install.inspect_archive(data, tag, digest)
    print(tag, len(files), "files", digest)
    return target


if __name__ == "__main__":
    build(ROOT / "dist")
