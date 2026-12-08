"""Offline test: the repository text is in English (AGENTS.md rule 7).

Test version: 1.0.2

Changelog:
1.0.2 - 2026-12-08 - the stop-word list covers the Italian words missed in the 0.52.0 lines; the limits of the scan (scanned suffixes, UTF-8 only, no symlinks) are documented.
1.0.1 - 2026-12-08 - the Italian stop words and the Italian sample sentence are stored reversed, so the file itself holds no Italian text.
1.0.0 - 2026-12-08 - first version: scans the text files of the repository for Italian sentences; the Italian language catalogues are the only allowed exceptions.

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
SKIP_DIRS = {".git", "__pycache__", "node_modules", ".venv", "dist", "build"}
TEXT_SUFFIXES = {".md", ".py", ".yaml", ".yml", ".json", ".sh", ".js", ".html", ".txt", ".toml", ".cfg"}
TEXT_NAMES = {"Dockerfile"}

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


def text_files() -> list[Path]:
    out = []
    for p in ROOT.rglob("*"):
        if not p.is_file() or p.is_symlink() or (SKIP_DIRS & set(p.relative_to(ROOT).parts)):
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


if __name__ == "__main__":
    unittest.main()
