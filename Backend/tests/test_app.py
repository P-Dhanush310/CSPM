import unittest

try:
    from fastapi.testclient import TestClient
    from Backend.main import app
except ModuleNotFoundError:  # pragma: no cover - depends on installed packages
    TestClient = None
    app = None


@unittest.skipIf(TestClient is None or app is None, "FastAPI dependencies are not installed")
class AppRouteTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_healthcheck(self):
        response = self.client.get("/healthz")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})

    def test_expected_routes_exist(self):
        paths = {route.path for route in app.routes}

        self.assertIn("/aws/scan", paths)
        self.assertIn("/opa/evaluate", paths)
        self.assertIn("/prowler/run", paths)
        self.assertIn("/securityhub/findings", paths)
        self.assertIn("/terraform/init", paths)
