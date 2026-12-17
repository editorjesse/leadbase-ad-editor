"""Search for live action footage or fetch one selected Pixabay file."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
import tempfile
from urllib.request import Request, HTTPRedirectHandler, build_opener

if __package__:
    from . import archive_broll
else:
    import archive_broll

ENDPOINT = "https://leadbase-broll-pilot.jesse-finkle.workers.dev/v1/footage"
MAX_BYTES = 256 * 1024 * 1024


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def pixabay(terms):
    req = Request(ENDPOINT, data=terms.encode("ascii"), headers={
        "Content-Type":"text/plain", "User-Agent":"Leadbase-Ad-Editor/" + archive_broll.VERSION})
    with build_opener(NoRedirect).open(req, timeout=20) as r:
        data = json.loads(r.read(131072))
    if not isinstance(data, dict) or data.get("source") != "Pixabay" or not isinstance(data.get("candidates"),list):
        raise ValueError("Invalid search response")
    return data


def search(terms, model):
    terms = " ".join(terms.lower().split())
    if len(terms)>64 or not re.fullmatch(r"[a-z][a-z0-9-]*( [a-z0-9-]+){0,5}", terms):
        raise ValueError("Use 1 to 6 generic English shot keywords only")
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._ /:+-]{0,95}", model):
        raise ValueError("Supply a short model name")
    try:
        data = pixabay(terms)
        if data["candidates"]:
            return data
        reason = "No matching Pixabay footage"
    except (OSError, ValueError, KeyError, TypeError):
        reason = "Pixabay search unavailable"
    fallback = archive_broll.search(terms, model)
    return dict(fallback, source="Internet Archive", fallback=reason)


def fetch_one(url, destination):
    if not re.fullmatch(r"https://cdn\.pixabay\.com/videos?/(?:[0-9]+/)*[A-Za-z0-9_-]+\.mp4", url):
        raise ValueError("Use a direct Pixabay CDN MP4 from the search result")
    destination = Path(destination)
    if destination.suffix.lower() != ".mp4" or destination.exists() or destination.is_symlink():
        raise ValueError("Choose a new local MP4 filename")
    req = Request(url, headers={"User-Agent":"Leadbase-Ad-Editor/" + archive_broll.VERSION})
    digest = hashlib.sha256()
    size = 0
    with build_opener(NoRedirect).open(req,timeout=40) as r, tempfile.TemporaryFile() as temp:
        if r.status != 200 or int(r.headers.get("Content-Length",0)) > MAX_BYTES:
            raise ValueError("Choose a smaller complete clip")
        for block in iter(lambda:r.read(1024*1024), b""):
            if not size and block[4:8] != b"ftyp":
                raise ValueError("Invalid MP4")
            size += len(block)
            if size > MAX_BYTES:
                raise ValueError("Clip too large")
            temp.write(block)
            digest.update(block)
        if not size or size != int(r.headers.get("Content-Length", size)):
            raise ValueError("Incomplete download")
        temp.seek(0)
        with destination.open("xb") as f:
            for block in iter(lambda:temp.read(1024*1024), b""):
                f.write(block)
    return dict(source="Pixabay", path=str(destination), bytes=size, sha256=digest.hexdigest())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    find = sub.add_parser("search")
    find.add_argument("terms")
    find.add_argument("--model", required=True)
    fetch = sub.add_parser("fetch")
    fetch.add_argument("url")
    fetch.add_argument("output")
    args = parser.parse_args()
    try:
        result = search(args.terms,args.model) if args.action=="search" else fetch_one(args.url,args.output)
        print(json.dumps(result,indent=2))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print("B-roll " + args.action + " failed (" + type(exc).__name__ + "). Check inputs or use another shot.", file=sys.stderr)
        return 1
    return 0


if __name__=="__main__":
    sys.exit(main())
