"""The page must never show a clean result that the tools did not give."""

import json
import unittest
from subprocess import CompletedProcess
from unittest.mock import patch

import scan

CLEAN = {"name": "app", "commits": 3, "packages": 5, "tests": "success", "secrets": 0, "vulnerabilities": 0}


def osv(code: int, groups: list[dict]) -> CompletedProcess[str]:
    package = {"package": {"name": "left", "version": "1", "ecosystem": "npm"}, "groups": groups}
    return CompletedProcess([], code, json.dumps({"results": [{"packages": [package, package]}]}))


class SavingTest(unittest.TestCase):
    def saved(self, repos: list[dict]) -> list[str]:
        texts: list[str] = []
        self.assertEqual(scan.save_if_clean(repos, "2026-12-26", texts.append), bool(texts))
        return texts

    def test_a_clean_scan_is_saved(self) -> None:
        result = json.loads(self.saved([CLEAN])[0])
        self.assertEqual((result["secrets"], result["repos"][0]["packages"]), (0, 5))

    def test_a_finding_or_an_empty_scan_is_not_saved(self) -> None:
        for repos in ([], [CLEAN, CLEAN | {"secrets": 1}], [CLEAN | {"vulnerabilities": 2}]):
            self.assertEqual(self.saved(repos), [])


class PackagesTest(unittest.TestCase):
    def test_the_same_package_and_problem_count_once(self) -> None:
        with patch.object(scan, "run", return_value=osv(1, [{"ids": ["GHSA-1", "CVE-1"]}])):
            self.assertEqual(scan.check_packages("app"), (1, 1))

    def test_a_scanner_that_stops_is_not_a_clean_result(self) -> None:
        for answer in (CompletedProcess([], 127, ""), osv(1, [])):
            with patch.object(scan, "run", return_value=answer), self.assertRaises(scan.ScanFailed):
                scan.check_packages("app")


if __name__ == "__main__":
    unittest.main()
