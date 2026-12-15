#!/usr/bin/env python3
"""Apply the GitHub repository metadata (description, homepage, topics) stored in the repository.

Tool version: 1.0.0

Usage:
  python3 tools/github_repo_metadata.py --repo OWNER/REPO [--write] [--file PATH]

Options:
  --repo OWNER/REPO  the GitHub repository to update (required)
  --write            apply the changes; without it the tool only shows the differences
  --file PATH        metadata file (default: .github/repository.json next to the
                     repository root)
  -h, --help         show the help

The metadata file holds "description" (at most 350 characters), "homepage"
(empty or starting with https://) and "topics" (at most 20 entries, no
duplicates, each one matching ^[a-z0-9][a-z0-9-]{0,49}$). Invalid values stop
the tool with exit code 2 before any network call.

The token is read from the GITHUB_TOKEN environment variable and is never
printed or logged. Without a token, a read-only run uses anonymous access (the
repository must be public); --write needs a token.

Changelog of this tool:

- 1.0.0 (2026-12-08): first version. Reads .github/repository.json, compares it
  with the GitHub repository, prints the differences and applies them with
  --write (one PATCH for description and homepage, one PUT for the topics).
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

DEFAULT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_FILE = ".github/repository.json"

API_BASE = "https://api.github.com"
ACCEPT_HEADER = "application/vnd.github+json"
API_VERSION_HEADER = "2022-11-28"

MAX_DESCRIPTION = 350
MAX_TOPICS = 20
TOPIC_PATTERN = re.compile(r"^[a-z0-9][a-z0-9-]{0,49}$")
REPO_PATTERN = re.compile(r"^[A-Za-z0-9._-]+/[A-Za-z0-9._-]+$")

USAGE = """usage: github_repo_metadata.py --repo OWNER/REPO [--write] [--file PATH]

applies the GitHub repository metadata (description, homepage, topics)
stored in .github/repository.json.

options:
  --repo OWNER/REPO  the GitHub repository to update (required)
  --write            apply the changes; without it only the differences are shown
  --file PATH        metadata file (default: .github/repository.json)
  -h, --help         show this help

the token is read from the GITHUB_TOKEN environment variable.
"""


class ToolError(Exception):
    """A problem the user must fix: reported on stderr, exit code 2."""


class GitHubError(Exception):
    """An HTTP error from the GitHub API: reported on stderr, exit code 1."""

    def __init__(self, status, message):
        super().__init__(f"GitHub API error {status}: {message}")
        self.status = status


def parse_args(argv):
    """Parse the command line. Return the options namespace."""
    parser = argparse.ArgumentParser(
        prog="github_repo_metadata.py",
        usage=USAGE.strip(),
        add_help=False,
    )
    parser.add_argument("--repo", required=True, metavar="OWNER/REPO")
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--file", dest="file", default=None, metavar="PATH")
    parser.add_argument("-h", "--help", action="help", default=argparse.SUPPRESS)
    options = parser.parse_args(argv)
    repo = options.repo.strip()
    if not repo:
        raise ToolError("--repo needs OWNER/REPO")
    if not REPO_PATTERN.match(repo):
        raise ToolError(
            "--repo must be OWNER/REPO (letters, digits, dot, dash or "
            f"underscore only): {repo!r}"
        )
    options.repo = repo
    return options


def load_metadata(path):
    """Read and validate the metadata file. Return (description, homepage, topics)."""
    try:
        with open(path, encoding="utf-8") as handle:
            data = json.load(handle)
    except FileNotFoundError:
        raise ToolError(f"{path}: file not found")
    except OSError as exc:
        raise ToolError(f"{path}: {exc}")
    except json.JSONDecodeError as exc:
        raise ToolError(f"{path}: invalid JSON: {exc}")
    if not isinstance(data, dict):
        raise ToolError(f"{path}: the top level must be a JSON object")
    description = data.get("description")
    if not isinstance(description, str):
        raise ToolError(f"{path}: 'description' must be a string")
    if len(description) > MAX_DESCRIPTION:
        raise ToolError(f"{path}: 'description' is longer than {MAX_DESCRIPTION} characters")
    homepage = data.get("homepage", "")
    if not isinstance(homepage, str):
        raise ToolError(f"{path}: 'homepage' must be a string")
    if homepage and not homepage.startswith("https://"):
        raise ToolError(f"{path}: 'homepage' must be empty or start with https://")
    topics = data.get("topics")
    if not isinstance(topics, list):
        raise ToolError(f"{path}: 'topics' must be a list")
    if len(topics) > MAX_TOPICS:
        raise ToolError(f"{path}: 'topics' has more than {MAX_TOPICS} entries")
    seen = set()
    for topic in topics:
        if not isinstance(topic, str) or not TOPIC_PATTERN.match(topic):
            raise ToolError(f"{path}: invalid topic {topic!r}")
        if topic in seen:
            raise ToolError(f"{path}: duplicate topic {topic!r}")
        seen.add(topic)
    return description, homepage, topics


def topic_diff(current, wanted):
    """Return (to_add, to_remove) between the current and wanted topic lists."""
    current_set = set(current)
    wanted_set = set(wanted)
    to_add = [topic for topic in wanted if topic not in current_set]
    to_remove = [topic for topic in current if topic not in wanted_set]
    return to_add, to_remove


def is_up_to_date(current, description, homepage, topics):
    """True when the GitHub state equals the metadata file."""
    if current.get("description") != description or current.get("homepage") != homepage:
        return False
    _, to_remove = topic_diff(current.get("topics") or [], topics)
    return not to_remove


def print_differences(out, current, description, homepage, topics):
    """Print the differences field by field. Return True when something differs."""
    differs = False
    if current.get("description") != description:
        differs = True
        out.write(f"description: {current.get('description')!r} -> {description!r}\n")
    if current.get("homepage") != homepage:
        differs = True
        out.write(f"homepage: {current.get('homepage')!r} -> {homepage!r}\n")
    to_add, to_remove = topic_diff(current.get("topics") or [], topics)
    if to_add:
        differs = True
        out.write(f"topics to add: {to_add}\n")
    if to_remove:
        differs = True
        out.write(f"topics to remove: {to_remove}\n")
    return differs


class GitHubClient:
    """Minimal GitHub REST client. The network goes through get/patch/put only."""

    def __init__(self, token=None):
        self.token = token

    def request(self, method, path, body=None):
        """Send one request. Return the parsed JSON response ({} when empty)."""
        url = path if path.startswith("http") else API_BASE + path
        data = json.dumps(body).encode("utf-8") if body is not None else None
        request = urllib.request.Request(url, data=data, method=method)
        request.add_header("Accept", ACCEPT_HEADER)
        request.add_header("X-GitHub-Api-Version", API_VERSION_HEADER)
        if self.token:
            request.add_header("Authorization", f"Bearer {self.token}")
        if data is not None:
            request.add_header("Content-Type", "application/json")
        try:
            with urllib.request.urlopen(request) as response:
                payload = response.read()
        except urllib.error.HTTPError as exc:
            raise GitHubError(exc.code, self._error_message(exc))
        except urllib.error.URLError as exc:
            raise GitHubError(0, str(exc.reason))
        if not payload:
            return {}
        return json.loads(payload.decode("utf-8"))

    @staticmethod
    def _error_message(exc):
        """The GitHub error message, without any token."""
        try:
            payload = json.loads(exc.read().decode("utf-8"))
            message = payload.get("message")
            if message:
                return message
        except (OSError, ValueError):
            pass
        return exc.reason

    def get(self, path):
        """GET a path. Return the parsed JSON response."""
        return self.request("GET", path)

    def patch(self, path, body):
        """PATCH a path with a JSON body. Return the parsed JSON response."""
        return self.request("PATCH", path, body)

    def put(self, path, body):
        """PUT a path with a JSON body. Return the parsed JSON response."""
        return self.request("PUT", path, body)


def run(repo, metadata_path, write, client, out):
    """Compare the metadata file with GitHub and apply it when write is set.

    Return the exit code: 0 on success, 1 on a GitHub error.
    """
    description, homepage, topics = load_metadata(metadata_path)
    repo_path = f"/repos/{repo}"
    current = client.get(repo_path)
    if is_up_to_date(current, description, homepage, topics):
        out.write("GitHub metadata already up to date\n")
        return 0
    out.write("Differences:\n")
    print_differences(out, current, description, homepage, topics)
    if not write:
        out.write("dry run: nothing written (use --write to apply)\n")
        return 0
    client.patch(repo_path, {"description": description, "homepage": homepage})
    client.put(f"{repo_path}/topics", {"names": topics})
    client.get(repo_path)
    out.write("applied\n")
    return 0


def main(argv, client=None):
    """Run the tool. Return 0 on success, 1 on a GitHub error, 2 on invalid input."""
    out = sys.stdout
    try:
        options = parse_args(argv)
    except SystemExit as exc:
        return exc.code if exc.code is not None else 0
    except ToolError as exc:
        sys.stderr.write(f"github_repo_metadata: {exc}\n")
        return 2
    if client is None:
        token = os.environ.get("GITHUB_TOKEN")
        if options.write and not token:
            sys.stderr.write("github_repo_metadata: --write needs the GITHUB_TOKEN environment variable\n")
            return 2
        client = GitHubClient(token=token)
    metadata_path = Path(options.file) if options.file else DEFAULT_ROOT / DEFAULT_FILE
    try:
        return run(options.repo, metadata_path, options.write, client, out)
    except ToolError as exc:
        sys.stderr.write(f"github_repo_metadata: {exc}\n")
        return 2
    except GitHubError as exc:
        sys.stderr.write(f"github_repo_metadata: {exc}\n")
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
