"""Offline test: the repository text is in English (AGENTS.md rule 7).

Test version: 1.0.0

Changelog:
1.0.0 - 2026-12-08 - first version: scans the text files of the repository (except .git, .tickets and build folders) for Italian sentences, with Italian stop words stored reversed; the Italian language catalogues are the only allowed exceptions.

Limits: only the suffixes in TEXT_SUFFIXES and the names in TEXT_NAMES are scanned (for example .cjs, .ts and .css are not), files that are not UTF-8 are skipped, and symbolic links are not read.

Run from the repository root:
    python3 -m unittest discover -s tests -v

Standard library only; no network.
"""
from __future__ import annotations

import fnmatch
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKIP_DIRS = {".git", ".tickets", "__pycache__", "node_modules", ".venv", "dist", "build"}
TEXT_SUFFIXES = {".md", ".py", ".yaml", ".yml", ".json", ".sh", ".js", ".html", ".txt", ".toml", ".cfg"}
TEXT_NAMES = {"Dockerfile"}

# Italian end-user language catalogues (owner rule of 2026-12-07); messages.py is the "it"/"en" message catalogue of the Windows helper, and this file holds the reversed stop words.
ALLOWED_OTHER_LANGUAGE = (
    "*/translations/it.yaml",
    "*/i18n/it.json",
    "mfi-wifi-setup/mfi_wifi_setup/messages.py",
    "tests/test_english_text.py",
)

# Italian stop words, stored reversed so that this file holds no Italian text
# (same idea as PRIVATE_NAMES_B64 in tests/test_repository.py).
ITALIAN_WORDS_REVERSED = (
    "li alled elled ilged ehc onn onos otseuq atseuq ondauq éhcrep ehcrep ehcna opod ingo aznes "
    "arocna ittut len allen lus allus lad allad alla eneiv eved ilg anu ied led è "
    "àig onatser itarappa itattoda icnunna otlocsa ovissap"
)
ITALIAN_WORDS = {word[::-1] for word in ITALIAN_WORDS_REVERSED.split()}
MIN_ITALIAN_WORDS = 3


def looks_italian(line: str) -> bool:
    """True when the line has at least three different words from ITALIAN_WORDS."""
    words = set(re.findall(r"[a-zàèéìòù]+", line.lower()))
    return len(words & ITALIAN_WORDS) >= MIN_ITALIAN_WORDS


def matches(rel: str, pattern: str) -> bool:
    """True when the relative path (with /) matches the exclusion pattern."""
    return fnmatch.fnmatchcase(rel, pattern)


def is_allowed(rel: str) -> bool:
    return any(matches(rel, pattern) for pattern in ALLOWED_OTHER_LANGUAGE)


def is_skipped(rel: str) -> bool:
    """True when a folder of the relative path (with /) is in SKIP_DIRS."""
    return bool(SKIP_DIRS & set(rel.split("/")))


def text_files() -> list[Path]:
    out = []
    for p in ROOT.rglob("*"):
        if not p.is_file() or p.is_symlink() or is_skipped(p.relative_to(ROOT).as_posix()):
            continue
        if p.suffix.lower() in TEXT_SUFFIXES or p.name in TEXT_NAMES:
            out.append(p)
    return out


def italian_lines() -> list[str]:
    hits = []
    for p in sorted(text_files()):
        rel = p.relative_to(ROOT).as_posix()
        if is_allowed(rel):
            continue
        try:
            text = p.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            # Not UTF-8 text: skipped by design, see the module docstring.
            continue
        for number, line in enumerate(text.splitlines(), start=1):
            if looks_italian(line):
                hits.append(f"{rel}:{number}: {line[:80]}")
    return hits


class TestEnglishText(unittest.TestCase):
    def test_repository_text_is_english(self):
        hits = italian_lines()
        self.assertEqual(hits, [], "\n".join(hits[:20]))

    def test_rule_flags_italian_and_passes_english(self):
        italian_sample = " ".join(sorted(ITALIAN_WORDS)[:3])
        self.assertTrue(looks_italian(italian_sample))
        self.assertFalse(looks_italian("- The module is not connected to the running server yet."))

    def test_rule_flags_changelog_sentence_of_0_52_0(self):
        sample = " ".join(word[::-1] for word in ("ilg", "itarappa", "àig", "itattoda"))
        self.assertTrue(looks_italian(sample))

    def test_allowed_files_exist(self):
        rels = [p.relative_to(ROOT).as_posix() for p in text_files()]
        for pattern in ALLOWED_OTHER_LANGUAGE:
            with self.subTest(pattern=pattern):
                self.assertTrue(any(matches(rel, pattern) for rel in rels), f"no file matches {pattern}")

    def test_skipped_folders(self):
        self.assertTrue(is_skipped(".tickets/T-1/ticket.md"))
        self.assertTrue(is_skipped("mfi-server/__pycache__/x.py"))
        self.assertFalse(is_skipped("docs/PROTOCOL.md"))
        self.assertFalse(is_skipped("tests/test_english_text.py"))

    def test_rule_threshold_is_three_distinct_words(self):
        words = sorted(ITALIAN_WORDS)
        self.assertEqual(MIN_ITALIAN_WORDS, 3)
        self.assertFalse(looks_italian(" ".join(words[:2])))
        self.assertFalse(looks_italian(" ".join([words[0]] * 5)))
        self.assertTrue(looks_italian(" ".join(words[:3])))
        self.assertTrue(looks_italian("The " + " ".join(words[:3]) + " module."))


if __name__ == "__main__":
    unittest.main()
