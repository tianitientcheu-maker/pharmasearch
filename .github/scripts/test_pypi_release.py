"""Offline checks for the release gate."""

import hashlib
import json
import unittest
import urllib.error
from unittest.mock import patch

import pypi_release as release


class PublishingTests(unittest.TestCase):
    def setUp(self):
        self.wheel, self.source = release.names("v0.1.0")
        self.files = {self.wheel: "a" * 64, self.source: "b" * 64}

    def test_tag_syntax(self):
        for bad in ("0.1.0", "v1.2.3\n", "../main", "v01.2.3", "v1.2.3rc1", "v0.1.0 other"):
            with self.subTest(tag=bad), self.assertRaises(ValueError):
                release.names(bad)
        self.assertEqual(release.names("v1.20.3")[1], "pharmasearch-1.20.3.tar.gz")

    def test_missing_project_and_network_failure(self):
        for code in (404, 403, 500):
            error = urllib.error.HTTPError(release.INDEX, code, "test", {}, None)
            with error, patch.object(release, "get", side_effect=error):
                if code == 404:
                    self.assertEqual(release.missing("0.1.0", self.files), set(self.files))
                else:
                    with self.assertRaises(urllib.error.HTTPError):
                        release.missing("0.1.0", self.files)

    def test_timeout_is_bounded(self):
        with (
            patch.object(release.urllib.request, "urlopen", side_effect=TimeoutError) as fetch,
            patch.object(release.time, "sleep"),
            self.assertRaises(TimeoutError),
        ):
            release.get(release.INDEX)
        self.assertEqual(fetch.call_count, 3)

    def test_resume_exact_files_only(self):
        def remaining(files):
            response = {"info": {"name": "pharmasearch"}, "releases": {"0.1.0": files}}
            with patch.object(release, "get", return_value=json.dumps(response)):
                return release.missing("0.1.0", self.files)

        a, b = [
            {"filename": name, "yanked": False, "digests": {"sha256": sha}}
            for name, sha in self.files.items()
        ]
        self.assertEqual(remaining([a]), {self.source})
        self.assertEqual(remaining([a, b]), set())
        for extra in (
            a,
            dict(b, yanked=True),
            dict(b, filename="other"),
            dict(b, digests=a["digests"]),
        ):
            with self.assertRaises(ValueError):
                remaining([a, extra])

    def test_reject_replaced_first_manifest_even_if_github_and_files_agree(self):
        files = {self.wheel: b"wheel", self.source: b"sdist"}
        files["SHA256SUMS.txt"] = "".join(
            f"{hashlib.sha256(data).hexdigest()}  {name}\n" for name, data in files.items()
        ).encode()
        owner = {"id": release.OWNER}
        assets = [
            {
                "name": name,
                "state": "uploaded",
                "uploader": owner,
                "digest": "sha256:" + hashlib.sha256(data).hexdigest(),
            }
            for name, data in files.items()
        ]
        api = [
            {"workflow_runs": [{"head_sha": release.FIRST_COMMIT, "conclusion": "success"}]},
            {
                "tag_name": "v0.1.0",
                "published_at": "date",
                "draft": False,
                "author": owner,
                "assets": assets,
            },
        ]
        with (
            patch.object(release, "github", side_effect=api),
            patch.object(
                release, "get", side_effect=lambda link: files[link.rsplit("/", 1)[1]]
            ),
            patch.object(
                release.subprocess,
                "check_output",
                side_effect=[
                    release.FIRST_COMMIT,
                    b'[project]\nname="pharmasearch"\nversion="0.1.0"',
                ],
            ),
            patch.object(release.subprocess, "run"),
            self.assertRaisesRegex(ValueError, "First release changed"),
        ):
            release.qualified("v0.1.0")
