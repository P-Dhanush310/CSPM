import unittest

from Backend.opa.opa_runner import _extract_violations


class OpaRunnerTests(unittest.TestCase):
    def test_extract_violations_from_list(self):
        payload = {
            "result": [
                {
                    "expressions": [
                        {
                            "value": {
                                "deny": [
                                    "S3 bucket 'public-bucket' should not be public",
                                    "IAM role 'admin-role' has overly permissive access",
                                ]
                            }
                        }
                    ]
                }
            ]
        }

        self.assertEqual(
            _extract_violations(payload),
            [
                "S3 bucket 'public-bucket' should not be public",
                "IAM role 'admin-role' has overly permissive access",
            ],
        )

    def test_extract_violations_handles_missing_result(self):
        self.assertEqual(_extract_violations({}), [])
