"""Verify a published GitHub release before handing digests to the isolated PyPI job."""

import hashlib
import http.client
import json
import os
import re
import subprocess
import sys
import time
import tomllib
import urllib.error
import urllib.request
from pathlib import Path

REPO = "tianitientcheu-maker/pharmasearch"
OWNER = 288787223
INDEX = "https://pypi.org/pypi/pharmasearch/json"
FIRST_COMMIT = "c07ba92b069ecf6a5318e909b6358540e0b8ef1d"
FIRST_MANIFEST = "e598c95bd5200542ecdc7931277e351bcb2485eba7aff596b0c4c0c43829daad"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def github(path):
    return json.loads(subprocess.check_output(["gh", "api", f"repos/{REPO}/{path}"]))


def get(url):
    req = urllib.request.Request(url, headers={"Cache-Control": "no-cache"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=35) as response:
                return response.read()
        except urllib.error.HTTPError as exc:
            exc.close()
            if exc.code not in (502, 503, 504) or attempt == 2:
                raise
        except (
            TimeoutError,
            ConnectionError,
            urllib.error.URLError,
            http.client.IncompleteRead,
        ):
            if attempt == 2:
                raise
        time.sleep(2**attempt)


def names(tag):
    require(
        re.fullmatch(r"v(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)", tag),
        "Expected a tag such as v0.1.0",
    )
    stem = f"pharmasearch-{tag[1:]}"
    return stem + "-py3-none-any.whl", stem + ".tar.gz"


def qualified(tag):
    wheel, source = names(tag)
    ref = f"refs/tags/{tag}"
    sha = subprocess.check_output(["git", "rev-parse", ref + "^{commit}"], text=True).strip()
    subprocess.run(["git", "merge-base", "--is-ancestor", sha, "HEAD"], check=True)
    project = tomllib.loads(
        subprocess.check_output(["git", "show", ref + ":pyproject.toml"]).decode()
    )["project"]
    require(
        project["name"] == "pharmasearch" and project["version"] == tag[1:],
        "Wrong project or version",
    )
    runs = github(
        f"actions/workflows/checks.yml/runs?branch=main&event=push&head_sha={sha}&per_page=1"
    )
    require(runs["workflow_runs"], "No main branch checks for this tag")
    latest = runs["workflow_runs"][0]
    require(
        latest["head_sha"] == sha and latest["conclusion"] == "success",
        "Checks must pass for the tagged commit on main",
    )
    release = github(f"releases/tags/{tag}")
    require(
        release["tag_name"] == tag
        and release["published_at"]
        and not release["draft"]
        and release["author"]["id"] == OWNER,
        "Expected a published owner release",
    )
    assets = {a["name"]: a for a in release["assets"]}
    manifest = "SHA256SUMS.txt"
    require(
        len(release["assets"]) == 3 and set(assets) == {wheel, source, manifest},
        "Unexpected release files",
    )
    digests = {}
    for name, asset in assets.items():
        require(
            asset["state"] == "uploaded" and asset["uploader"]["id"] == OWNER,
            "Unapproved upload",
        )
        data = get(f"https://github.com/{REPO}/releases/download/{tag}/{name}")
        digest = hashlib.sha256(data).hexdigest()
        require(asset["digest"] == "sha256:" + digest, "GitHub asset digest mismatch")
        if name == manifest:
            if tag == "v0.1.0":
                require(
                    sha == FIRST_COMMIT and digest == FIRST_MANIFEST, "First release changed"
                )
            lines = data.decode("ascii").splitlines()
        else:
            digests[name] = digest
    require(
        sorted(lines) == sorted(f"{d}  {n}" for n, d in digests.items()), "Manifest mismatch"
    )
    print(f"Verified {tag} at {sha} against GitHub assets and {manifest}")
    return digests


def missing(version, digests):
    try:
        index = json.loads(get(INDEX))
    except urllib.error.HTTPError as exc:
        if exc.code != 404 or exc.url != INDEX:
            raise
        return set(digests)
    require(index["info"]["name"] == "pharmasearch", "Wrong PyPI project")
    remaining = set(digests)
    for item in index["releases"].get(version, []):
        name = item["filename"]
        require(
            name in remaining
            and not item["yanked"]
            and item["digests"]["sha256"] == digests[name],
            "Unexpected, withdrawn or conflicting PyPI file",
        )
        remaining.remove(name)
    return remaining


def main():
    tag = os.environ["RELEASE_TAG"]
    wheel, source = names(tag)
    version = tag[1:]
    if sys.argv[1:] == ["--verify-index"]:
        expected = {wheel: os.environ["WHEEL_SHA"], source: os.environ["SOURCE_SHA"]}
        for delay in (0, 5, 10, 20, 30, 45):
            time.sleep(delay)
            if not missing(version, expected):
                print("Both PyPI digests match the verified release")
                return
        raise RuntimeError("PyPI has not indexed both files")
    digests = qualified(tag)
    pending = missing(version, digests)
    with Path(os.environ["GITHUB_OUTPUT"]).open("a", encoding="utf-8") as output:
        print(f"version={version}", file=output)
        for key, name in (("wheel", wheel), ("source", source)):
            print(f"{key}={digests[name]}", file=output)
            print(f"need_{key}={str(name in pending).lower()}", file=output)
            print(name, digests[name], "pending" if name in pending else "already on PyPI")


if __name__ == "__main__":
    main()
