"""Find Internet Archive footage candidates. Never uploads or grants clearance."""
import argparse
import json
from pathlib import Path
import re
from urllib.error import HTTPError
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

BASE = "https://archive.org"
VERSION = (Path(__file__).resolve().parents[3] / "VERSION").read_text().strip()
SIGNALS = {
    "publicdomain/zero/1.0": "CC0",
    "publicdomain/mark/1.0": "Public Domain Mark",
    "licenses/publicdomain": "legacy public domain dedication",
}
NOTICE = "Candidates only. Check origin, terms, releases and actual pictures before ad use."


def signal(value):
    if isinstance(value, list):
        value = value[0] if len(value) == 1 else None
    if isinstance(value, str):
        match = re.fullmatch(r"https?://creativecommons\.org/([a-z0-9./]+)/?", value.strip())
        if match:
            return SIGNALS.get(match[1].rstrip("/"))


def read_json(url, model):
    request = Request(url, headers={"User-Agent": f"Leadbase-Ad-Editor/{VERSION} ({model})"})
    limit = 8 * 1024 * 1024
    with urlopen(request, timeout=20) as response:
        raw = response.read(limit + 1)
    if len(raw) > limit:
        raise ValueError("Large metadata response. Choose a smaller item.")
    result = json.loads(raw)
    if not isinstance(result, dict) or result.get("error"):
        raise ValueError("Archive returned an error. Use a simpler search or a different item.")
    return result


def candidate(meta):
    ident = meta.get("identifier", "")
    label = signal(meta.get("licenseurl"))
    if not label or not isinstance(ident, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,99}", ident):
        return None
    return dict(id=ident, title=meta.get("title"), creator=meta.get("creator"),
                page=f"{BASE}/details/{ident}", signal=label, licenseurl=meta["licenseurl"])


def search(terms, model, wide=False):
    # Match visible subjects or actions, avoiding hits on incidental text in descriptions.
    words = re.findall(r"\w+", terms)
    if not 1 <= len(words) <= 6 or len(terms) > 80:
        raise ValueError("Use one to six generic visual keywords.")
    query = ["mediatype:movies", "licenseurl:*publicdomain*"]
    if not wide:
        query.append('(collection:stock_footage OR subject:"stock footage" OR subject:"stock video" OR subject:"b-roll" OR subject:"b roll")')
    query.extend(f'(title:"{w}" OR subject:"{w}")' for w in words)
    params = urlencode({"q": " AND ".join(query), "fl[]": "identifier,title,creator,licenseurl",
                        "output": "json", "rows": 15})
    docs = read_json(f"{BASE}/advancedsearch.php?{params}", model)["response"]["docs"]
    return {"notice": NOTICE, "candidates": [c for d in docs if (c := candidate(d))]}


def inspect_item(ident, model):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,99}", ident):
        raise ValueError("Use the Archive identifier only.")
    raw = read_json(f"{BASE}/metadata/{ident}", model)
    meta = raw.get("metadata", {})
    result = candidate(meta)
    if (not result or result["id"] != ident or meta.get("mediatype") != "movies"
            or meta.get("access-restricted-item") in (True, "true", "1")
            or raw.get("is_dark") or raw.get("is_restricted")):
        raise ValueError("Missing, restricted, mismatched or unsupported Archive item.")
    result.update(notice=NOTICE, rights=meta.get("rights"), source=meta.get("source"),
                  description=str(meta.get("description", ""))[:1200], files=[])
    for f in raw.get("files", []):
        name = f.get("name", "")
        if (f.get("private") or f.get("restricted") or not name.lower().endswith(
                (".mp4", ".mov", ".m4v", ".webm", ".mkv", ".mpg", ".mpeg", ".avi"))
                or any(x in ("", ".", "..") for x in name.split("/")) or "\\" in name):
            continue
        info = {k: f.get(k) for k in ("name", "size", "width", "height", "length", "source", "sha1")}
        info["url"] = f"{BASE}/download/{ident}/{quote(name)}"
        result["files"].append(info)
    return result


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--model", required=True, help="Actual model name for the Archive User-Agent")
    sub = cli.add_subparsers(dest="command", required=True)
    find = sub.add_parser("search")
    find.add_argument("terms")
    find.add_argument("--wide", action="store_true", help="Include movies outside stock categories")
    sub.add_parser("item").add_argument("id")
    args = cli.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._ /:+-]{0,95}", args.model):
        cli.error("Supply a short model name.")
    try:
        result = (search(args.terms, args.model, args.wide) if args.command == "search"
                  else inspect_item(args.id, args.model))
        print(json.dumps(result, indent=2))
    except HTTPError as exc:
        cli.exit(1, f"Archive HTTP {exc.code}. Stop. Retry-After: {exc.headers.get('Retry-After', 'unspecified')}\n")
    except (OSError, ValueError, KeyError, TypeError) as exc:
        cli.exit(1, f"Archive unavailable or invalid response: {exc}\n")


if __name__ == "__main__":
    main()
