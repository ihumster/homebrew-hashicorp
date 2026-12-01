import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import requests

from utils import release_check


def release(tag, **fields):
    return {"tag_name": tag, **fields}


def page(releases, *, next_page=False):
    response = Mock()
    response.json.return_value = releases
    response.links = {"next": {}} if next_page else {}
    return response


class LatestReleaseTests(unittest.TestCase):
    def test_selects_highest_stable_tag_across_pages(self):
        pages = [
            page([
                release("v1.8.19", name="Latest"),
                release("v2.9.9"),
                release("v9.0.0", draft=True),
                release("v8.0.0", prerelease=True),
                release("v7.0.0-rc.1"),
                release("v6.0.0+ent"),
            ], next_page=True),
            page([release("v2.10.0", name="Any display title"), release("v2.2.0")]),
        ]
        with patch.object(release_check.requests, "get", side_effect=pages) as get:
            self.assertEqual(release_check.get_latest_release("example"), "2.10.0")
        self.assertEqual([c.kwargs["params"]["page"] for c in get.call_args_list], [1, 2])
        self.assertTrue(all(c.args[0].endswith("/example/releases") for c in get.call_args_list))

    def test_new_major_wins(self):
        response = page([release("v2.99.99"), release("v3.0.0")])
        with patch.object(release_check.requests, "get", return_value=response):
            self.assertEqual(release_check.get_latest_release("example"), "3.0.0")

    def test_no_stable_releases(self):
        with patch.object(release_check.requests, "get", return_value=page([release("v3.0.0-beta1")])):
            self.assertIsNone(release_check.get_latest_release("example"))

    def test_failed_later_page_does_not_return_partial_result(self):
        with patch.object(release_check.requests, "get", side_effect=[
            page([release("v1.8.19")], next_page=True),
            requests.Timeout(),
        ]):
            self.assertIsNone(release_check.get_latest_release("example"))


class FormulaUpdateTests(unittest.TestCase):
    def test_skipped_updates_never_fetch_checksums_or_write_formula(self):
        for current, candidate in [
            ("2.1.0", "1.8.19"), ("2.1.0", "2.0.9"), ("2.1.0", "2.1.0"),
            ("2.1.0", None), ("unsupported", "3.0.0"),
        ]:
            with self.subTest(current=current, candidate=candidate):
                with tempfile.TemporaryDirectory() as root:
                    formula = Path(root, "example.rb")
                    original = f'  version "{current}"\n'
                    formula.write_text(original)
                    with (
                        patch.object(release_check, "directory", root),
                        patch.object(release_check, "load_hcl_config", return_value={"formula": []}),
                        patch.object(release_check, "get_latest_release", return_value=candidate),
                        patch.object(release_check, "get_product_sha256") as checksums,
                    ):
                        release_check.main()
                    checksums.assert_not_called()
                    self.assertEqual(formula.read_text(), original)

    def test_renders_upgrade_with_new_version_and_checksums(self):
        with tempfile.TemporaryDirectory() as root:
            formula = Path(root, "example.rb")
            formula.write_text('  version "2.9.9"\n')
            config = {"formula": [{"product": "example", "architectures": [{}]}]}
            with (
                patch.object(release_check, "directory", root),
                patch.object(release_check, "load_hcl_config", return_value=config),
                patch.object(release_check, "get_latest_release", return_value="2.10.0"),
                patch.object(release_check, "get_product_sha256", return_value={"linux_amd64_sha": "abc"}) as checksums,
                patch.object(release_check, "template") as template,
            ):
                template.render.side_effect = lambda conf: f'{conf["version"]}:{conf["architectures"][0]["linux_amd64_sha"]}'
                release_check.main()
            checksums.assert_called_once_with("example", "2.10.0")
            self.assertEqual(formula.read_text(), "2.10.0:abc")


if __name__ == "__main__":
    unittest.main()
