"""Offline structure tests for the oce-mfi-home-assistant repository.

Version: 1.5.0

Changelog:
1.5.0 - 2026-11-17 - private data scan allows 192.168.2.20: the fixed address of the setup page of every mFi Wi-Fi device in setup mode (vendor design, the same on every device, not a site address; measured on an mPower mini, docs/PROTOCOL.md). The exception is exact: other addresses of that network are still reported.
1.4.0 - 2026-11-16 - personal names stored base64-encoded so the public test file does not contain them; publication files checked.
1.3.0 - 2026-11-15 - private data scan allows 172.30.32.2 (Home Assistant ingress address used by mfi-server/mfi_server/api.py).
1.2.0 - 2026-11-15 - private data scan covers every private IPv4 range (10/8, 172.16/12, 192.168/16) instead of three home addresses; documented exceptions in ALLOWED_MATCHES.
1.1.0 - 2026-11-15 - Dockerfile BUILD_VERSION must equal the add-on version; stale version headers in add-on files are reported.
1.0.0 - 2026-11-15 - first version: versions vs changelogs, repository.yaml,
        add-on folder layout, AGENTS.md size, no vendor files, no private data.
        Each scanner is also tested on planted samples, so a green run cannot
        come from a scanner that matches nothing.

Run from the repository root:
    python3 -m unittest discover -s tests -v

Standard library only; no network, no git, no Docker (DevAgentAi runs tests in
a container without network).
"""
from __future__ import annotations

import base64
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
THIS_FILE = Path(__file__).resolve()
SKIP_DIRS = {".git", ".tickets", "__pycache__", ".venv", "node_modules"}

VENDOR_SUFFIXES = {".jar", ".zip", ".deb", ".bin", ".unf", ".exe", ".dmg", ".pkg"}
VENDOR_NAMES = {"db.gz", "ace.jar", "mfi.unix.zip", "firmware.bin"}

PRIVATE_NAMES_B64 = ("b3NjYXI=",)  # personal names, base64 so the file itself does not contain them

PRIVATE_PATTERNS = {
    "private IPv4 address": re.compile(r"(?<![\d.])(?:10\.\d{1,3}\.\d{1,3}\.\d{1,3}|172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3}|192\.168\.\d{1,3}\.\d{1,3})(?!\d|\.\d)"),
    "UNC path to a LAN share": re.compile(r"\\\\\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\\"),
    "local Windows drive path": re.compile(r"\b[A-Z]:\\[A-Za-z_]"),
    "personal name": re.compile(r"(?i)\b(?:" + "|".join(re.escape(base64.b64decode(n).decode("ascii")) for n in PRIVATE_NAMES_B64) + r")\b"),
    "e-mail address": re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\.[A-Za-z]{2,}"),
    "MAC address": re.compile(r"(?i)\b(?:[0-9a-f]{2}:){5}[0-9a-f]{2}\b"),
}

ALLOWED_MATCHES = {
    "192.168.1.20": "factory default IP of mFi devices, official Quick Start Guides (docs/PROTOCOL.md)",
    "192.168.2.20": "setup-page address of every mFi Wi-Fi device in setup mode (own access point), measured on an mPower mini 2026-11-17 (docs/PROTOCOL.md)",
    "172.30.32.2": "Home Assistant Supervisor ingress address, developers.home-assistant.io (mfi-server/mfi_server/api.py)",
    "00:27:22:00:00:01": "test fixture MAC address with colons in test_discovery_rule.py (not a real device)",
}

TEXT_SUFFIXES = {".md", ".yaml", ".yml", ".json", ".py", ".sh", ".txt", ".toml", ".cfg", ""}
RULES_LIMIT = 12000  # DevAgentAi regole_max_car default
RULES_FILES = ["AGENTS.md", "docs/ARCHITECTURE.md"]

SEMVER = r"(\d+\.\d+\.\d+)"


def repo_files() -> list[Path]:
    out = []
    for p in ROOT.rglob("*"):
        if p.is_file() and not (SKIP_DIRS & set(p.relative_to(ROOT).parts)):
            out.append(p)
    return out


def newest_changelog_version(path: Path) -> str | None:
    m = re.search(r"^##\s+" + SEMVER, path.read_text(encoding="utf-8"), flags=re.M)
    return m.group(1) if m else None


def addon_version(config: Path) -> str | None:
    m = re.search(r'^version:\s*["\']?' + SEMVER + r'["\']?\s*$', config.read_text(encoding="utf-8"), flags=re.M)
    return m.group(1) if m else None


def dockerfile_build_version(dockerfile: Path) -> str | None:
    m = re.search(r'^ARG BUILD_VERSION="' + SEMVER + r'"\s*$', dockerfile.read_text(encoding="utf-8"), flags=re.M)
    return m.group(1) if m else None


def stale_version_headers(name: str, text: str, version: str) -> list[str]:
    hits = []
    for rx in (re.compile(r"^#\s*Version:\s*" + SEMVER, flags=re.M), re.compile(r"^Version\s+" + SEMVER, flags=re.M)):
        for m in rx.finditer(text):
            found = m.group(1)
            if found != version:
                line = text.count("\n", 0, m.start()) + 1
                hits.append(f"{name}:{line}: {found} != {version}")
    return hits


def addon_dirs() -> list[Path]:
    return sorted(p.parent for p in ROOT.glob("*/config.yaml"))


def vendor_hits(paths: list[Path]) -> list[str]:
    return [str(p) for p in paths if p.suffix.lower() in VENDOR_SUFFIXES or p.name.lower() in VENDOR_NAMES]


def private_hits(name: str, text: str) -> list[str]:
    hits = []
    for label, rx in PRIVATE_PATTERNS.items():
        for m in rx.finditer(text):
            if m.group(0) in ALLOWED_MATCHES:
                continue
            line = text.count("\n", 0, m.start()) + 1
            hits.append(f"{name}:{line}: {label}: {m.group(0)!r}")
    return hits


class TestScannersCatchPlantedSamples(unittest.TestCase):
    """Guards against a green run caused by scanners that never match."""

    def test_private_scanner_flags_each_pattern(self):
        samples = {
            "private IPv4 address": "host 192.168.1.228 here",
            "UNC path to a LAN share": r"see \\10.0.0.5\share\x",
            "local Windows drive path": r"open W:\_FOLDER now",
            "personal name": "written by " + base64.b64decode(PRIVATE_NAMES_B64[0]).decode("ascii").capitalize(),
            "e-mail address": "mail someone@example.org",
            "MAC address": "mac 24:A4:3C:01:02:03",
        }
        for label, text in samples.items():
            with self.subTest(label=label):
                self.assertTrue(any(label in h for h in private_hits("sample", text)), label)

    def test_private_scanner_allows_documented_factory_ip(self):
        self.assertEqual(private_hits("sample", "factory default IP 192.168.1.20"), [])
        self.assertEqual(private_hits("sample", "setup page https://192.168.2.20/status.cgi"), [])
        # the exception is exact: a neighbour address of the same network is still reported
        self.assertTrue(any("private IPv4 address" in h for h in private_hits("sample", "client 192.168.2.21")))

    def test_private_ip_scanner_covers_all_ranges(self):
        positive = [
            "ip 10.1.2.3 here",
            "ip 172.16.0.1 here",
            "ip 172.31.255.1 here",
            "ip 192.168.5.5 here",
            "see http://192.168.1.5:6080/inform",
            "server 192.168.1.9.",
        ]
        for text in positive:
            with self.subTest(text=text):
                self.assertTrue(any("private IPv4 address" in h for h in private_hits("sample", text)), text)
        negative = [
            "ip 172.32.0.1 here",
            "dns 8.8.8.8 here",
            "firmware 2.1.11.1309",
            "multicast 233.89.188.1",
        ]
        for text in negative:
            with self.subTest(text=text):
                self.assertEqual(private_hits("sample", text), [], text)

    def test_vendor_scanner_flags_binaries(self):
        planted = [Path("x/ace.jar"), Path("x/mFi.unix.zip"), Path("x/backup.unf"), Path("x/firmware.bin")]
        self.assertEqual(len(vendor_hits(planted)), 4)
        self.assertEqual(vendor_hits([Path("x/README.md"), Path("x/Dockerfile")]), [])

    def test_stale_version_scanner_flags_old_header(self):
        self.assertEqual(len(stale_version_headers("x", "# Version: 0.1.0 (old)\n", "0.1.2")), 1)
        self.assertEqual(len(stale_version_headers("x", "Version 0.1.0 - history\n", "0.1.2")), 1)
        self.assertEqual(stale_version_headers("x", "# Version: 0.1.2\n", "0.1.2"), [])
        self.assertEqual(stale_version_headers("x", "Controller version 2.1.11\n", "0.1.2"), [])


class TestRepository(unittest.TestCase):
    def test_version_matches_changelog(self):
        version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
        self.assertRegex(version, "^" + SEMVER + "$")
        self.assertEqual(version, newest_changelog_version(ROOT / "CHANGELOG.md"))

    def test_repository_yaml_keys(self):
        text = (ROOT / "repository.yaml").read_text(encoding="utf-8")
        for key in ("name", "url", "maintainer"):
            with self.subTest(key=key):
                self.assertRegex(text, rf"(?m)^{key}:\s*\S+")

    def test_rules_files_fit_devagentai_limit(self):
        total = sum(len((ROOT / f).read_text(encoding="utf-8")) for f in RULES_FILES)
        self.assertLess(total, RULES_LIMIT, f"{RULES_FILES} = {total} characters")

    def test_no_vendor_files(self):
        self.assertEqual(vendor_hits(repo_files()), [])

    def test_no_private_data(self):
        hits = []
        for p in repo_files():
            if p.resolve() == THIS_FILE or p.suffix.lower() not in TEXT_SUFFIXES:
                continue
            try:
                text = p.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            hits += private_hits(str(p.relative_to(ROOT)), text)
        self.assertEqual(hits, [], "\n".join(hits))


class TestAddons(unittest.TestCase):
    def test_each_addon_has_required_files(self):
        for d in addon_dirs():
            for f in ("config.yaml", "Dockerfile", "README.md", "CHANGELOG.md"):
                with self.subTest(addon=d.name, file=f):
                    self.assertTrue((d / f).is_file(), f"{d.name}/{f} missing")

    def test_each_addon_version_matches_its_changelog(self):
        for d in addon_dirs():
            with self.subTest(addon=d.name):
                v = addon_version(d / "config.yaml")
                self.assertIsNotNone(v, f"{d.name}/config.yaml has no semantic version")
                self.assertEqual(v, newest_changelog_version(d / "CHANGELOG.md"))

    def test_each_addon_build_version_matches_config(self):
        for d in addon_dirs():
            with self.subTest(addon=d.name):
                build = dockerfile_build_version(d / "Dockerfile")
                self.assertIsNotNone(build, f"{d.name}/Dockerfile has no ARG BUILD_VERSION")
                self.assertEqual(build, addon_version(d / "config.yaml"))

    def test_addon_files_have_no_stale_version_header(self):
        for d in addon_dirs():
            with self.subTest(addon=d.name):
                version = addon_version(d / "config.yaml")
                hits = []
                for p in sorted(d.rglob("*")):
                    if not p.is_file() or p.name == "CHANGELOG.md":
                        continue
                    if p.suffix.lower() not in TEXT_SUFFIXES and p.name != "Dockerfile":
                        continue
                    hits += stale_version_headers(str(p.relative_to(d)), p.read_text(encoding="utf-8"), version)
                self.assertEqual(hits, [], "\n".join(hits))

    def test_each_addon_declares_slug_and_arch(self):
        for d in addon_dirs():
            text = (d / "config.yaml").read_text(encoding="utf-8")
            with self.subTest(addon=d.name):
                self.assertRegex(text, r"(?m)^slug:\s*\S+")
                self.assertRegex(text, r"(?m)^arch:")


class TestPublication(unittest.TestCase):
    def test_publication_files_exist(self):
        for f in ("LICENSE", "SECURITY.md", "CONTRIBUTING.md", ".github/workflows/tests.yml"):
            with self.subTest(file=f):
                self.assertTrue((ROOT / f).is_file(), f"{f} missing")

    def test_workflow_runs_both_test_suites(self):
        text = (ROOT / ".github/workflows/tests.yml").read_text(encoding="utf-8")
        self.assertIn("python3 -m unittest discover -s tests -v", text)
        self.assertIn("python3 -m unittest discover -s mfi-server/tests -t mfi-server -v", text)
        self.assertIn("docker build", text)

    def test_readme_is_not_marked_private(self):
        text = (ROOT / "README.md").read_text(encoding="utf-8").lower()
        for phrase in ("private repository", "while the repository is private", "to be decided"):
            with self.subTest(phrase=phrase):
                self.assertNotIn(phrase, text)


if __name__ == "__main__":
    unittest.main()
