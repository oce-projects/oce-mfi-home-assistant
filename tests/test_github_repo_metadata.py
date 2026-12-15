"""Offline tests for tools/github_repo_metadata.py (standard library only).

The GitHub network is replaced by a fake client that records the calls, so the
tests never touch the network. The real .github/repository.json of the
repository is read and checked against the tool rules.
"""

import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "tools" / "github_repo_metadata.py"
METADATA_FILE = ROOT / ".github" / "repository.json"

_spec = importlib.util.spec_from_file_location("github_repo_metadata", SCRIPT)
tool = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tool)

REPO = "octo/example"

CURRENT_STATE = {
    "description": "old description",
    "homepage": "",
    "topics": ["old-topic", "keep-topic"],
}


class FakeClient:
    """Records the calls and answers from a fixed state."""

    def __init__(self, state=None):
        self.state = dict(state if state is not None else CURRENT_STATE)
        self.calls = []

    def get(self, path):
        self.calls.append(("GET", path, None))
        return dict(self.state)

    def patch(self, path, body):
        self.calls.append(("PATCH", path, body))
        self.state.update(body)
        return {}

    def put(self, path, body):
        self.calls.append(("PUT", path, body))
        self.state["topics"] = list(body["names"])
        return {}

    def count(self, method):
        return sum(1 for call in self.calls if call[0] == method)


def run_main(argv, client):
    """Run tool.main with captured stdout and stderr. Return (code, out, err)."""
    out = io.StringIO()
    err = io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = tool.main(argv, client=client)
    return code, out.getvalue(), err.getvalue()


def write_metadata(root, data):
    """Write a metadata file in a temporary folder and return its path."""
    path = root / "repository.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


class RepositoryFileTest(unittest.TestCase):
    """The real .github/repository.json must follow the tool rules."""

    def test_repository_file_is_valid(self):
        description, homepage, topics = tool.load_metadata(METADATA_FILE)
        self.assertLessEqual(len(description), 350)
        self.assertTrue(homepage.startswith("https://"))
        self.assertEqual(len(topics), 20)
        self.assertEqual(len(set(topics)), 20)
        for topic in topics:
            self.assertRegex(topic, r"^[a-z0-9][a-z0-9-]{0,49}$")

    def test_repository_file_parses_with_json_tool(self):
        text = METADATA_FILE.read_text(encoding="utf-8")
        self.assertEqual(json.loads(text)["topics"], tool.load_metadata(METADATA_FILE)[2])


class DryRunTest(unittest.TestCase):
    """Without --write the tool never writes on GitHub."""

    def test_dry_run_reads_once_and_writes_nothing(self):
        client = FakeClient()
        code, out, err = run_main(["--repo", REPO, "--file", str(METADATA_FILE)], client)
        self.assertEqual(code, 0, err)
        self.assertEqual(client.count("GET"), 1)
        self.assertEqual(client.count("PATCH"), 0)
        self.assertEqual(client.count("PUT"), 0)
        self.assertIn("Differences:", out)
        self.assertIn(f"homepage: '' -> {tool.load_metadata(METADATA_FILE)[1]!r}", out)
        self.assertIn("topics to add:", out)
        self.assertIn("topics to remove:", out)
        self.assertIn("dry run", out)

    def test_up_to_date_prints_message_and_writes_nothing(self):
        description, homepage, topics = tool.load_metadata(METADATA_FILE)
        state = {"description": description, "homepage": homepage, "topics": list(topics)}
        client = FakeClient(state)
        code, out, err = run_main(["--repo", REPO, "--file", str(METADATA_FILE)], client)
        self.assertEqual(code, 0, err)
        self.assertIn("GitHub metadata already up to date", out)
        self.assertEqual(client.count("PATCH"), 0)
        self.assertEqual(client.count("PUT"), 0)

    def test_up_to_date_with_write_still_writes_nothing(self):
        description, homepage, topics = tool.load_metadata(METADATA_FILE)
        state = {"description": description, "homepage": homepage, "topics": list(topics)}
        client = FakeClient(state)
        code, out, err = run_main(
            ["--repo", REPO, "--file", str(METADATA_FILE), "--write"], client
        )
        self.assertEqual(code, 0, err)
        self.assertIn("GitHub metadata already up to date", out)
        self.assertEqual(client.count("PATCH"), 0)
        self.assertEqual(client.count("PUT"), 0)


class WriteTest(unittest.TestCase):
    """With --write the tool sends one PATCH and one PUT with the file values."""

    def test_write_sends_one_patch_and_one_put(self):
        client = FakeClient()
        code, out, err = run_main(
            ["--repo", REPO, "--file", str(METADATA_FILE), "--write"], client
        )
        self.assertEqual(code, 0, err)
        self.assertEqual(client.count("PATCH"), 1)
        self.assertEqual(client.count("PUT"), 1)
        description, homepage, topics = tool.load_metadata(METADATA_FILE)
        patch = next(call for call in client.calls if call[0] == "PATCH")
        put = next(call for call in client.calls if call[0] == "PUT")
        self.assertEqual(patch[1], f"/repos/{REPO}")
        self.assertEqual(patch[2], {"description": description, "homepage": homepage})
        self.assertEqual(put[1], f"/repos/{REPO}/topics")
        self.assertEqual(put[2], {"names": topics})
        self.assertIn("applied", out)


class InvalidMetadataTest(unittest.TestCase):
    """Invalid values stop the tool with exit code 2 before any network call."""

    def test_invalid_topic_is_rejected(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        path = write_metadata(
            Path(temp.name),
            {"description": "d", "homepage": "", "topics": ["Home_Assistant"]},
        )
        client = FakeClient()
        code, out, err = run_main(["--repo", REPO, "--file", str(path)], client)
        self.assertEqual(code, 2)
        self.assertEqual(client.calls, [])
        self.assertIn("invalid topic", err)

    def test_too_many_topics_is_rejected(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        topics = [f"topic-{index}" for index in range(21)]
        path = write_metadata(
            Path(temp.name), {"description": "d", "homepage": "", "topics": topics}
        )
        client = FakeClient()
        code, out, err = run_main(["--repo", REPO, "--file", str(path)], client)
        self.assertEqual(code, 2)
        self.assertEqual(client.calls, [])
        self.assertIn("topics", err)

    def test_duplicate_topic_is_rejected(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        path = write_metadata(
            Path(temp.name),
            {"description": "d", "homepage": "", "topics": ["iot", "iot"]},
        )
        client = FakeClient()
        code, out, err = run_main(["--repo", REPO, "--file", str(path)], client)
        self.assertEqual(code, 2)
        self.assertEqual(client.calls, [])
        self.assertIn("duplicate topic", err)


class RepoFormatTest(unittest.TestCase):
    """An invalid --repo value stops the tool with exit code 2 before any network call."""

    def test_repo_without_slash_is_rejected(self):
        client = FakeClient()
        code, out, err = run_main(
            ["--repo", "notarepo", "--file", str(METADATA_FILE)], client
        )
        self.assertEqual(code, 2)
        self.assertEqual(client.calls, [])
        self.assertIn("--repo", err)

    def test_repo_with_path_traversal_is_rejected(self):
        client = FakeClient()
        code, out, err = run_main(
            ["--repo", "../../other-endpoint", "--file", str(METADATA_FILE)], client
        )
        self.assertEqual(code, 2)
        self.assertEqual(client.calls, [])
        self.assertIn("--repo", err)


class TokenTest(unittest.TestCase):
    """The token is never printed, and --write needs it."""

    def test_token_is_not_in_output(self):
        token = "secret-test-token"
        env = dict(os.environ)
        env["GITHUB_TOKEN"] = token
        script = (
            "import importlib.util, io, sys\n"
            f"spec = importlib.util.spec_from_file_location('tool', {str(SCRIPT)!r})\n"
            "tool = importlib.util.module_from_spec(spec)\n"
            "spec.loader.exec_module(tool)\n"
            "class FakeClient:\n"
            "    def __init__(self):\n"
            "        self.token = None\n"
            "    def get(self, path):\n"
            f"        return dict({CURRENT_STATE!r})\n"
            "    def patch(self, path, body):\n"
            "        return {}\n"
            "    def put(self, path, body):\n"
            "        return {}\n"
            f"code = tool.main(['--repo', {REPO!r}, '--file', {str(METADATA_FILE)!r}], client=FakeClient())\n"
            "sys.exit(code)\n"
        )
        result = subprocess.run(
            [sys.executable, "-c", script],
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=60,
            env=env,
            cwd=str(ROOT),
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn(token, result.stdout)
        self.assertNotIn(token, result.stderr)

    def test_write_without_token_exits_two(self):
        env = dict(os.environ)
        env.pop("GITHUB_TOKEN", None)
        script = (
            "import importlib.util, sys\n"
            f"spec = importlib.util.spec_from_file_location('tool', {str(SCRIPT)!r})\n"
            "tool = importlib.util.module_from_spec(spec)\n"
            "spec.loader.exec_module(tool)\n"
            f"sys.exit(tool.main(['--repo', {REPO!r}, '--write']))\n"
        )
        result = subprocess.run(
            [sys.executable, "-c", script],
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=60,
            env=env,
            cwd=str(ROOT),
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("GITHUB_TOKEN", result.stderr)


if __name__ == "__main__":
    unittest.main()
