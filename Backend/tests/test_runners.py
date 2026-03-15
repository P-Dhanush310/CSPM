import unittest
from unittest.mock import patch

from Backend.services.prowler_runner import run_prowler_scan
from Backend.utils.terraform_runner import run_terraform_init


class RunnerTests(unittest.TestCase):
    def test_terraform_init_raises_when_binary_missing(self):
        with patch(
            "Backend.utils.terraform_runner.resolve_executable",
            side_effect=FileNotFoundError("missing"),
        ):
            with self.assertRaisesRegex(RuntimeError, "missing"):
                run_terraform_init()

    def test_prowler_scan_raises_when_binary_missing(self):
        with patch(
            "Backend.services.prowler_runner.resolve_executable",
            side_effect=FileNotFoundError("missing"),
        ):
            with self.assertRaisesRegex(RuntimeError, "missing"):
                run_prowler_scan()
