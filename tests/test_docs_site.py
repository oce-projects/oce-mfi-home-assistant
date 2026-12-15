"""Offline tests for the documentation site in docs/ (standard library only).

Version: 1.0.0
"""
from __future__ import annotations

import re
import unittest
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
SITE_PAGES = ("index.md", "installation.md", "original-controller.md", "mfi-server.md",
              "migration.md", "troubleshooting.md", "faq.md", "reference.md")
EXCLUDED_DOCS_FILES = {"DEVAGENTAI.md", "REBUILD-PLAN.md"}
EXCLUDED_DOCS_DIRS = {"design"}
LIQUID_TAGS = ("{{", "{%")
MD_LINK = re.compile(r"\]\(([^)\s]+)\)")
ADD_REPO_LINK = re.compile(r"my\.home-assistant\.io/redirect/supervisor_add_addon_repository/\?repository_url=([^)\s]+)")
FRONT_MATTER = re.compile(r"\A---\n(.*?)\n---\n", re.S)
URL_LINE = re.compile(r"(?m)^url:\s*(\S+)\s*$")


def repository_yaml_url() -> str:
    """Return the 'url:' value of repository.yaml."""
    text = (ROOT / "repository.yaml").read_text(encoding="utf-8")
    match = URL_LINE.search(text)
    if match is None:
        raise RuntimeError("no url: line in repository.yaml")
    return match.group(1)


def docs_markdown_files() -> list[Path]:
    """Return every Markdown file under docs/, sorted, minus the excluded ones."""
    files = []
    for path in sorted(DOCS.rglob("*.md")):
        rel = path.relative_to(DOCS)
        if rel.name in EXCLUDED_DOCS_FILES:
            continue
        if rel.parts and rel.parts[0] in EXCLUDED_DOCS_DIRS:
            continue
        files.append(path)
    return files


def front_matter_keys(text: str) -> set[str]:
    """Return the front matter keys at the start of text, or an empty set."""
    match = FRONT_MATTER.match(text)
    if match is None:
        return set()
    keys = set()
    for line in match.group(1).splitlines():
        key = line.split(":", 1)[0].strip()
        if key:
            keys.add(key)
    return keys


def relative_link_targets(text: str) -> list[str]:
    """Return the relative link targets of text (no scheme, no anchor-only)."""
    targets = []
    for target in MD_LINK.findall(text):
        if target.startswith(("http://", "https://", "mailto:", "#")):
            continue
        rel = target.split("#", 1)[0]
        if rel:
            targets.append(rel)
    return targets


def excluded_paths_from_config() -> set[str]:
    """Return the paths of the exclude: list of docs/_config.yml, without a trailing slash."""
    text = (DOCS / "_config.yml").read_text(encoding="utf-8")
    parts = text.split("\nexclude:\n", 1)
    if len(parts) < 2:
        raise RuntimeError("no exclude: list in docs/_config.yml")
    paths = set()
    for line in parts[1].splitlines():
        if not line.startswith("  - "):
            break
        paths.add(line[4:].strip().rstrip("/"))
    return paths


class TestDocsConfig(unittest.TestCase):
    def test_config_theme_and_baseurl(self):
        text = (DOCS / "_config.yml").read_text(encoding="utf-8")
        self.assertIn("remote_theme: just-the-docs/just-the-docs@v0.12.0", text)
        self.assertIn("baseurl: /oce-mfi-home-assistant", text)


class TestDocsPages(unittest.TestCase):
    def test_site_pages_exist(self):
        for name in SITE_PAGES:
            self.assertTrue((DOCS / name).is_file(), name)

    def test_site_pages_have_front_matter(self):
        for name in SITE_PAGES:
            text = (DOCS / name).read_text(encoding="utf-8")
            keys = front_matter_keys(text)
            self.assertTrue({"title", "nav_order"} <= keys, name)

    def test_no_liquid_tags(self):
        # Only the Liquid tags are checked in the existing docs/ files:
        # the ticket forbids changing them.
        for path in docs_markdown_files():
            text = path.read_text(encoding="utf-8")
            with self.subTest(path=str(path.relative_to(DOCS))):
                for tag in LIQUID_TAGS:
                    self.assertNotIn(tag, text)

    def test_site_page_links_exist(self):
        # Link checks apply only to the eight site pages: the existing
        # docs/ files must not be changed, so their links are not checked.
        excluded = excluded_paths_from_config()
        for name in SITE_PAGES:
            text = (DOCS / name).read_text(encoding="utf-8")
            for target in relative_link_targets(text):
                with self.subTest(page=name, target=target):
                    self.assertNotIn("..", target)
                    self.assertTrue((DOCS / target).is_file(), f"{name}: {target}")
                    for entry in sorted(excluded):
                        self.assertFalse(
                            target == entry or target.startswith(entry + "/"),
                            f"{name}: {target} is excluded from the published site",
                        )

    def test_excluded_lists_match_the_config(self):
        self.assertEqual(EXCLUDED_DOCS_FILES | EXCLUDED_DOCS_DIRS, excluded_paths_from_config())

    def test_mfi_server_options_exist_in_addon_config(self):
        # Every option named in the Options table of docs/mfi-server.md must be
        # a real key of the mfi-server add-on options, so a renamed option is
        # caught instead of leaving wrong documentation.
        config = (ROOT / "mfi-server" / "config.yaml").read_text(encoding="utf-8")
        parts = config.split("\noptions:\n", 1)
        if len(parts) < 2:
            self.fail("no options: section in mfi-server/config.yaml")
        section = parts[1].split("\nschema:\n", 1)[0]
        options = set(re.findall(r"(?m)^  ([a-z_]+):", section))
        self.assertTrue(options, "no option keys found in mfi-server/config.yaml")
        doc = (DOCS / "mfi-server.md").read_text(encoding="utf-8")
        rows = re.findall(r"(?m)^\| `([a-z_]+)` \|", doc)
        self.assertTrue(rows, "no option rows in the Options table of docs/mfi-server.md")
        for name in rows:
            with self.subTest(option=name):
                self.assertIn(name, options)

    def test_index_add_repository_button(self):
        text = (DOCS / "index.md").read_text(encoding="utf-8")
        found = ADD_REPO_LINK.findall(text)
        self.assertTrue(found, "no add-repository button in docs/index.md")
        for encoded in found:
            with self.subTest(encoded=encoded):
                self.assertEqual(urllib.parse.unquote(encoded), repository_yaml_url())


class TestDocsRulesCatchPlantedSamples(unittest.TestCase):
    def test_rules_match_planted_samples(self):
        self.assertEqual(LIQUID_TAGS, ("{{", "{%"))
        self.assertEqual(
            [t for t in ("a {{ b", "c {% d", "e") if any(tag in t for tag in LIQUID_TAGS)],
            ["a {{ b", "c {% d"],
        )
        self.assertEqual(
            relative_link_targets("see [x](../a.md) and [y](#z) and [w](https://example.org)"),
            ["../a.md"],
        )
        self.assertEqual(
            front_matter_keys("---\ntitle: A\nnav_order: 1\n---\nbody\n"),
            {"title", "nav_order"},
        )
        self.assertEqual(front_matter_keys("# no front matter\n"), set())


if __name__ == "__main__":
    unittest.main()
