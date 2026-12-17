import hashlib
import io
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import build
import install


class EditorTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory() as folder:
            cls.archive = build.build(Path(folder)).read_bytes()
        cls.tag = "v" + (build.ROOT / "VERSION").read_text().strip()

    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="Leadbase data ")
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name).resolve()
        self.root = self.home / ".leadbase-ad-editor"

    def test_reinstall_legacy_launcher_only(self):
        target = self.home / "launcher"
        target.mkdir()
        marker = target / "SKILL.md"
        legacy = install.LAUNCHER.replace("branded video ads including B-roll", "three branded video ads each")
        marker.write_text(legacy, encoding="utf-8")
        install.install(target)
        self.assertEqual(marker.read_text(encoding="utf-8"), install.LAUNCHER)
        marker.write_text(legacy + "Custom setting", encoding="utf-8")
        with self.assertRaises(ValueError):
            install.install(target)

    def online(self, tag=None, archive=None):
        tag = tag or self.tag
        archive = archive or self.archive
        url = f"https://github.com/{install.REPO}/releases/download/{tag}/{install.ASSET}"
        meta = dict(tag_name=tag, draft=False, prerelease=False, assets=[dict(
            browser_download_url=url, name=install.ASSET,
            digest="sha256:" + hashlib.sha256(archive).hexdigest())])
        return patch.object(install, "download", side_effect=lambda u, limit: {
            install.API: json.dumps(meta).encode(), url: archive}[u])

    def test_hosts(self):
        for host, directory in [('codex', '.agents'), ('claude', '.claude'), ('portable', '.leadbase-ad-editor')]:
            with self.online(), patch.object(Path, 'home', return_value=self.home), patch.object(
                    sys, "argv", ["install.py","install","--host",host]):
                install.main()
                install.main()
            launcher = self.home / directory / "skills/leadbase-ad-editor"
            self.assertTrue((launcher / "SKILL.md").is_file())
            self.assertEqual((launcher / "install.py").read_bytes(), Path(install.__file__).read_bytes())
        self.assertEqual(len(list((self.root / "releases").iterdir())), 1)

    def test_protect_existing(self):
        p = self.home / "custom"
        p.mkdir()
        (p / "SKILL.md").write_text("custom")
        with self.assertRaises(ValueError):
            install.install(p)
        self.assertEqual((p / "SKILL.md").read_text(), "custom")

    def test_update_resume_and_offline(self):
        with self.online():
            original = install.resolve(self.root)
        profile = self.root / "data" / "brand.json"
        profile.parent.mkdir()
        profile.write_text("{}")
        new = io.BytesIO()
        with ZipFile(io.BytesIO(self.archive)) as old, ZipFile(new, "w") as z:
            for name in old.namelist():
                z.writestr(name, b"99.0.0" if name == "VERSION" else old.read(name))
        with self.online("v99.0.0", new.getvalue()):
            updated = install.resolve(self.root)
        self.assertNotEqual(original, updated)
        with patch.object(install, "download", side_effect=OSError("offline")) as fetch:
            self.assertEqual(install.resolve(self.root, self.tag), original)
            fetch.assert_not_called()
            self.assertEqual(install.resolve(self.root), updated)
            with self.assertRaises(OSError):
                install.resolve(self.home / 'empty')
            updated.write_text("modified")
            with self.assertRaises(ValueError):
                install.resolve(self.root)
        self.assertEqual(profile.read_text(), "{}")

    def test_bad_download(self):
        with self.online():
            info = install.release_info()
            with patch.object(install, "release_info", return_value=(*info[:2], "0"*64)):
                with self.assertRaises(ValueError):
                    install.resolve(self.root)
        self.assertFalse((self.root / 'current').exists())
        bad = io.BytesIO()
        with ZipFile(bad, "w") as z:
            z.writestr("../outside", "no")
        with self.online(archive=bad.getvalue()), self.assertRaises(ValueError):
            install.resolve(self.root)
        self.assertFalse((self.root / "outside").exists())

    def test_packaged_links_and_project(self):
        with self.online():
            entry = install.resolve(self.root)
        package = entry.parents[2]
        for page in package.rglob("*.md"):
            for href in re.findall(r'\]\(([^)]+)\)', page.read_text(encoding="utf-8")):
                if href.startswith(("https://", "#")):
                    continue
                target = (page.parent / href.split("#")[0]).resolve()
                self.assertTrue(package in target.parents and target.is_file(), (page, href))
        tool = entry.parent / "scripts/project_files.py"
        delivery = self.home / "Client"
        for n in ("a","b"):
            source = self.home / (n + ".mov")
            source.write_bytes(n.encode())
            job = self.root / "data/Projects/demo/Videos" / n
            subprocess.run([sys.executable, str(tool), "init", str(job), "--source",
                            str(source), "--delivery-root", str(delivery)], check=True, capture_output=True)
            record = json.loads((job / "project.json").read_text())
            self.assertEqual(record["workflow_version"], self.tag)
            self.assertEqual(Path(record["original"]).read_bytes(), source.read_bytes())
            self.assertEqual(len(record["expected_exports"]), 4)
            self.assertFalse(record["choices"]["cleanup_authorized"])
            self.assertNotEqual(subprocess.run([sys.executable, str(tool), "plan-cleanup",
                                               str(job)], capture_output=True).returncode, 0)
            self.assertTrue((job / "Working Files").is_dir())

    def test_offline_motion_studies(self):
        import xml.etree.ElementTree as ET
        with self.online():
            refs = install.resolve(self.root).parent / "references"
        found = set()
        for chapter in refs.glob("*.md"):
            ids = re.findall(r"^### ([A-Z][0-9]+) · ", chapter.read_text(), re.M)
            if not ids:
                continue
            link = re.search(r"\]\(([-a-z]+\.svg)\)", chapter.read_text())
            self.assertIsNotNone(link, chapter.name)
            svg = ET.parse(refs / link.group(1)).getroot()
            for element in svg.iter():
                self.assertNotIn(element.tag.split("}")[-1], ["script", "image", "foreignObject"])
                self.assertFalse(any(key.endswith("href") for key in element.attrib))
            for code in ids:
                self.assertNotIn(code, found)
                found.add(code)
                strip = svg.find(f".//*[@id='{code}']")
                self.assertIsNotNone(strip, code)
                frames = strip.findall(".//*[@clip-path]")
                self.assertEqual(len(frames), 3, code)
                self.assertTrue(all(len(frame) for frame in frames), code)
                self.assertEqual(len({ET.tostring(frame) for frame in frames}), 3, code)
        self.assertEqual(len(found), 30)
