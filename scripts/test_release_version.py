"""Regression checks for stable/development separation; no network required."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import importlib.util

spec = importlib.util.spec_from_file_location("release_version", Path(__file__).with_name("release-version.py"))
release = importlib.util.module_from_spec(spec)
spec.loader.exec_module(release)


class ReleaseVersionTest(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.config = Path(self.directory.name) / "_config.yml"
        self.original = 'title: Chenile\nstable_version: "2.1.37"\ndevelopment_version: "2.1.38"\n'
        self.config.write_text(self.original)

    @patch.object(release, "verify_published")
    @patch.object(release, "latest_release", return_value="2.1.36")
    def test_corrects_stable_downward_and_preserves_development(self, latest, verify):
        with redirect_stdout(StringIO()):
            release.update(self.config)
        self.assertEqual(self.original.replace('stable_version: "2.1.37"', 'stable_version: "2.1.36"'),
                         self.config.read_text())
        verify.assert_called_once_with("2.1.36")

    @patch.object(release, "verify_published", side_effect=ValueError("not published"))
    def test_unpublished_version_does_not_change_config(self, verify):
        with self.assertRaises(ValueError):
            release.update(self.config, "2.1.99")
        self.assertEqual(self.original, self.config.read_text())

    @patch.object(release, "verify_published")
    @patch.object(release, "latest_release")
    def test_check_verifies_configured_version_without_updating(self, latest, verify):
        with redirect_stdout(StringIO()):
            release.update(self.config, check=True)
        verify.assert_called_once_with("2.1.37")
        latest.assert_not_called()
        self.assertEqual(self.original, self.config.read_text())

    @patch.object(release, "fetch_xml")
    def test_metadata_uses_release_instead_of_a_newer_prerelease(self, fetch):
        fetch.return_value = release.ET.fromstring('<metadata><versioning><release>2.1.36</release>'
                                                  '<latest>2.1.37-RC1</latest></versioning></metadata>')
        self.assertEqual("2.1.36", release.latest_release())

    @patch.object(release, "fetch_xml")
    def test_published_pom_must_match_coordinates(self, fetch):
        def pom(url):
            artifact = url.split("/")[-3]
            group = next(group for group, name in release.RELEASE_ROOTS if name == artifact)
            return release.ET.fromstring('<project xmlns="http://maven.apache.org/POM/4.0.0">'
                '<groupId>' + group + '</groupId><artifactId>' + artifact + '</artifactId>'
                '<version>2.1.36</version></project>')
        fetch.side_effect = pom
        release.verify_published("2.1.36")
        self.assertEqual(len(release.RELEASE_ROOTS), fetch.call_count)
        self.assertTrue(any("/org/chenile/bdd/chenile-bdd-parent/" in call.args[0]
                            for call in fetch.call_args_list))
        fetch.side_effect = None
        fetch.return_value = release.ET.fromstring('<project/>')
        with self.assertRaises(ValueError):
            release.verify_published("2.1.36")

    @patch.object(release, "fetch_xml")
    def test_parent_only_publication_cannot_advance_stable(self, fetch):
        parent = release.ET.fromstring('<project xmlns="http://maven.apache.org/POM/4.0.0">'
            '<groupId>org.chenile</groupId><artifactId>chenile-parent</artifactId>'
            '<version>2.1.38</version></project>')
        fetch.side_effect = [parent, ValueError("core not published")]
        with self.assertRaisesRegex(ValueError, "core not published"):
            release.update(self.config, "2.1.38")
        self.assertEqual(self.original, self.config.read_text())

    def test_rejects_prerelease_and_malformed_versions(self):
        for value in ["2.1.37-SNAPSHOT", "2.1.37-RC1", "2.1.36oops", "2.1.36\nextra"]:
            with self.subTest(value=value), self.assertRaises(ValueError):
                release.validate_version(value)


if __name__ == "__main__":
    unittest.main()
