import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

from importlib import import_module
ia = import_module("skills.leadbase-ad-editor.scripts.archive_broll")
projects = import_module("skills.leadbase-ad-editor.scripts.project_files")


class ArchiveTest(unittest.TestCase):
    item = dict(identifier="clip1", title="Sorting packages", creator="Example",
                licenseurl="https://creativecommons.org/publicdomain/zero/1.0/", mediatype="movies")

    def test_search(self):
        docs = [self.item, dict(self.item, licenseurl="https://creativecommons.org/licenses/by-nc/4.0/"),
                dict(self.item, licenseurl=None), dict(self.item, licenseurl="https://unrelated.test/publicdomain/zero/1.0/")]
        with patch.object(ia, "urlopen", return_value=io.BytesIO(json.dumps(
                {"response":{"docs":docs}}).encode())) as fetch:
            hits = ia.search("sorting parcels", "Test-model")
        req = fetch.call_args.args[0]
        self.assertEqual(req.get_method(), "GET")
        self.assertEqual(urlsplit(req.full_url).netloc, "archive.org")
        self.assertIn("Test-model", req.get_header("User-agent"))
        self.assertIn("mediatype:movies", parse_qs(urlsplit(req.full_url).query)["q"][0])
        self.assertEqual([h["id"] for h in hits["candidates"]], ["clip1"])

    def test_metadata(self):
        data = {"metadata":dict(self.item), "files":[dict(name="Raw 01.mp4",width="3840"),
            dict(name="../escape.mov"),dict(name="other.mp4", private="true"),dict(name="text.txt")]}
        with patch.object(ia, "read_json", return_value=data):
            result = ia.inspect_item("clip1", "Test")
            self.assertEqual([f["url"] for f in result["files"]],
                             ["https://archive.org/download/clip1/Raw%2001.mp4"])
            for k,v in (("access-restricted-item","true"),("licenseurl",["CC0","NC"]),
                        ("identifier","other"),("mediatype","audio")):
                data["metadata"] = {**self.item,k:v}
                with self.assertRaises(ValueError):
                    ia.inspect_item("clip1","Test")
        with self.assertRaises(ValueError):
            ia.inspect_item("../escape","Test")


class DeliveryTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        base = Path(temp.name).resolve()
        self.root = base / "Test"
        source = base / "example.mov"
        source.write_bytes(b"fixture")
        projects.initialize(self.root, source, base / "Delivery")
        self.data = projects.load(self.root)[1]
        self.paths = projects.final_paths(self.root, self.data)
        self.assertEqual(list(self.paths)[-1],"04-b-roll.mp4")
        self.assertEqual(self.paths["04-b-roll.mp4"].name,"Test-04-b-roll.mp4")
        for slot, path in list(self.paths.items())[:3]:
            path.parent.mkdir(exist_ok=True)
            path.write_text(slot)
        mock = patch.object(projects, "inspect_video", side_effect=lambda path, _: dict(
            path=str(path), sha256=projects.digest(path), fps=24, duration=30))
        mock.start()
        self.addCleanup(mock.stop)

    def test_fourth_required_and_protected(self):
        with self.assertRaises(FileNotFoundError):
            projects.seal(self.root,"ffprobe","fixture approval")
        path = self.paths["04-b-roll.mp4"]
        path.write_text("four")
        with self.assertRaises(ValueError):
            projects.seal(self.root,"ffprobe")
        self.data["review_exports"] = {"04-b-roll.mp4":{"sha256":"earlier"}}
        projects.save(self.root,self.data)
        with self.assertRaisesRegex(ValueError,"reviewed"):
            projects.seal(self.root,"ffprobe","fixture approval")
        self.data["review_exports"]["04-b-roll.mp4"]["sha256"] = projects.digest(path)
        self.data["b_roll_sources"] = [{"creator":"fixture"}]
        projects.save(self.root,self.data)
        projects.seal(self.root,"ffprobe","fixture approval")
        self.assertIn(str(path), projects.cleanup_plan(self.root)[2]["preserve"])
        self.assertEqual(projects.load(self.root)[1]["b_roll_sources"], self.data["b_roll_sources"])
        path.write_text("changed")
        with self.assertRaises(ValueError):
            projects.cleanup_plan(self.root)

    def test_only_explicit_omission(self):
        self.data["expected_exports"] = projects.EXPORTS[:-1]
        projects.save(self.root,self.data)
        with self.assertRaises(ValueError):
            projects.seal(self.root,"ffprobe","fixture approval")
        self.data["choices"]["omit_b_roll_request"] = "Drop B-roll for this recording"
        projects.save(self.root,self.data)
        saved = projects.seal(self.root,"ffprobe","fixture approval")
        self.assertEqual(list(saved["exports"]), projects.EXPORTS[:-1])


stock = import_module("skills.leadbase-ad-editor.scripts.stock_broll")


class StockTest(unittest.TestCase):
    def test_primary_and_fallback(self):
        data = dict(source="Pixabay",candidates=[{"id":45}])
        with patch.object(stock, "pixabay", return_value=data) as fetch, patch.object(
                ia,"search",return_value={"candidates":[]}) as fallback:
            self.assertEqual(stock.search(" Hands   SORTING ","Test"), data)
            fetch.assert_called_with("hands sorting")
            fallback.assert_not_called()
            fetch.return_value={"candidates":[]}
            self.assertEqual(stock.search("parcel","Test")["source"],"Internet Archive")
            fetch.side_effect=OSError()
            self.assertEqual(stock.search("parcel","Test")["source"],"Internet Archive")
            self.assertEqual(fallback.call_count,2)

    def test_no_data_or_external_download(self):
        with patch.object(stock,"build_opener") as send:
            for url in ["https://other.invalid/file.mp4","https://cdn.pixabay.com/video/../../a.mp4",
                        "https://cdn.pixabay.com@other.invalid/video/a.mp4"]:
                with self.assertRaises(ValueError):
                    stock.fetch_one(url,"test.mp4")
            with self.assertRaises(ValueError):
                stock.search("private@example.org","Test")
            send.assert_not_called()

    def test_public_search_uses_only_keywords(self):
        with patch.object(stock, "build_opener") as opener:
            response = opener.return_value.open.return_value.__enter__.return_value
            response.read.return_value = b'{"source":"Pixabay","candidates":[{"id":123}]}'
            self.assertEqual(stock.search("Couple walking", "Test")["source"], "Pixabay")
            request = opener.return_value.open.call_args.args[0]
            self.assertEqual(request.data, b"couple walking")
            self.assertFalse(request.has_header("Authorization"))
            self.assertTrue(request.full_url.endswith("/v1/footage"))
