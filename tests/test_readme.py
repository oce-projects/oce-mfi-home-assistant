"""Offline tests for the README badges and the Home Assistant add-repository button.

Version: 1.0.0

Standard library only; no network.
"""
from __future__ import annotations

import re
import unittest
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
README = ROOT / "README.md"

RAW_PREFIX = "https://raw.githubusercontent.com/oce-projects/oce-mfi-home-assistant/main/"

# The two support buttons, copied from README.md lines 3-4.
COFFEE_BUTTON = (
    "[![Buy me a coffee](https://img.shields.io/badge/Buy%20me%20a%20coffee-d9342b"
    "?logo=buymeacoffee&logoColor=white)](https://buymeacoffee.com/oscarcontatoengineering)"
)
PAYPAL_BUTTON = (
    "[![Donate via PayPal](https://img.shields.io/badge/Donate%20via%20PayPal-0070ba"
    "?logo=paypal&logoColor=white)](https://www.paypal.biz/OSCARCONTATO94)"
)

STATIC_BADGE = re.compile(r"img\.shields\.io/badge/(?!dynamic/)[^)\s]*\d+\.\d+")
LICENSE_BADGE = re.compile(r"img\.shields\.io/badge/license-")
DYNAMIC_URL = re.compile(r"img\.shields\.io/badge/dynamic/yaml\?([^)\s]+)")
ADD_REPO_LINK = re.compile(
    r"my\.home-assistant\.io/redirect/supervisor_add_addon_repository/\?repository_url=([^)\s]+)"
)
MD_LINK = re.compile(r"\]\(([^)\s]+)\)")


def repository_yaml_url() -> str:
    """Return the 'url:' value of repository.yaml."""
    text = (ROOT / "repository.yaml").read_text(encoding="utf-8")
    match = re.search(r"(?m)^url:\s*(\S+)\s*$", text)
    assert match is not None, "no url: line in repository.yaml"
    return match.group(1)


class TestReadme(unittest.TestCase):
    def test_title_then_support_buttons(self):
        lines = README.read_text(encoding="utf-8").splitlines()
        self.assertTrue(lines[0].startswith("# mFi for Home Assistant"))
        non_empty = [line for line in lines[1:] if line.strip()][:2]
        self.assertEqual(non_empty, [COFFEE_BUTTON, PAYPAL_BUTTON])

    def test_no_static_version_badge(self):
        text = README.read_text(encoding="utf-8")
        self.assertEqual(STATIC_BADGE.findall(text), [])
        self.assertEqual(LICENSE_BADGE.findall(text), [])

    def test_dynamic_badges_read_existing_files(self):
        text = README.read_text(encoding="utf-8")
        found = DYNAMIC_URL.findall(text)
        self.assertTrue(found, "no dynamic yaml badge in README.md")
        for query_string in found:
            params = urllib.parse.parse_qs(query_string)
            url = params["url"][0]
            self.assertTrue(url.startswith(RAW_PREFIX), url)
            rel = url[len(RAW_PREFIX):]
            with self.subTest(url=url):
                self.assertTrue((ROOT / rel).is_file(), f"{rel} missing")
                if params.get("query") == ["$.version"]:
                    self.assertRegex(
                        (ROOT / rel).read_text(encoding="utf-8"),
                        r"(?m)^version:",
                        f"{rel} has no version: line",
                    )

    def test_add_repository_button_matches_repository_yaml(self):
        text = README.read_text(encoding="utf-8")
        found = ADD_REPO_LINK.findall(text)
        self.assertTrue(found, "no add-repository button in README.md")
        for encoded in found:
            with self.subTest(encoded=encoded):
                self.assertEqual(urllib.parse.unquote(encoded), repository_yaml_url())

    def test_relative_links_exist(self):
        text = README.read_text(encoding="utf-8")
        for target in MD_LINK.findall(text):
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            rel = target.split("#", 1)[0]
            if not rel:
                continue
            with self.subTest(target=target):
                self.assertTrue((ROOT / rel).exists(), f"{rel} missing")


if __name__ == "__main__":
    unittest.main()
