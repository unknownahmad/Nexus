import os
import tempfile
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient


class TestApiKeyAuthAndReliability(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tmpdir = tempfile.TemporaryDirectory()
        cls._db_path = os.path.join(cls._tmpdir.name, "test_nexus.db")
        cls._env_patch = patch.dict(
            os.environ,
            {
                "DATABASE_URL": f"sqlite:///{cls._db_path}",
                "ADMIN_API_KEY": "test-valid-admin-key",
            },
        )
        cls._env_patch.start()

        import main as app_main

        cls.app_main = app_main
        cls.app_main.user_orm.Base.metadata.create_all(bind=cls.app_main.engine)

    @classmethod
    def tearDownClass(cls):
        cls.app_main.engine.dispose()
        cls._env_patch.stop()
        cls._tmpdir.cleanup()

    def test_root_health_check_is_public(self):
        with TestClient(self.app_main.app) as client:
            resp = client.get("/")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json()["status"], "Nexus API is Online")

    def test_correct_api_key_accepted(self):
        with TestClient(self.app_main.app) as client:
            resp = client.get("/users/", headers={"X-API-KEY": "test-valid-admin-key"})
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json(), [])

    def test_incorrect_api_key_rejected(self):
        with TestClient(self.app_main.app) as client:
            resp = client.get("/users/", headers={"X-API-KEY": "wrong-key"})
        self.assertEqual(resp.status_code, 403)

    def test_missing_request_header_rejected(self):
        with TestClient(self.app_main.app) as client:
            resp = client.get("/users/")
        self.assertEqual(resp.status_code, 403)

    def test_missing_server_side_key_rejected(self):
        with TestClient(self.app_main.app) as client:
            env_without_key = {k: v for k, v in os.environ.items() if k != "ADMIN_API_KEY"}
            with patch.dict(os.environ, env_without_key, clear=True):
                resp_no_header = client.get("/users/")
                resp_with_header = client.get("/users/", headers={"X-API-KEY": "anything"})
        self.assertEqual(resp_no_header.status_code, 500)
        self.assertEqual(resp_with_header.status_code, 500)

    def test_empty_server_side_key_rejected(self):
        with TestClient(self.app_main.app) as client:
            with patch.dict(os.environ, {"ADMIN_API_KEY": "   "}):
                resp_empty_header = client.get("/users/", headers={"X-API-KEY": ""})
                resp_whitespace_header = client.get("/users/", headers={"X-API-KEY": "   "})
                resp_no_header = client.get("/users/")
        self.assertEqual(resp_empty_header.status_code, 500)
        self.assertEqual(resp_whitespace_header.status_code, 500)
        self.assertEqual(resp_no_header.status_code, 500)

    def test_validate_config_fails_when_admin_key_missing_or_empty(self):
        env_without_key = {k: v for k, v in os.environ.items() if k != "ADMIN_API_KEY"}
        with patch.dict(os.environ, env_without_key, clear=True):
            with self.assertRaises(RuntimeError):
                self.app_main.validate_config()

        with patch.dict(os.environ, {"ADMIN_API_KEY": "   "}):
            with self.assertRaises(RuntimeError):
                self.app_main.validate_config()

    def test_booking_rejects_end_time_not_after_start_time(self):
        with TestClient(self.app_main.app) as client:
            resp = client.post(
                "/bookings/",
                headers={"X-API-KEY": "test-valid-admin-key"},
                json={
                    "user_id": 1,
                    "resource_id": 1,
                    "start_time": "2026-12-10T14:00:00",
                    "end_time": "2026-12-10T10:00:00",
                },
            )
        self.assertEqual(resp.status_code, 400)
        self.assertEqual(resp.json()["detail"], "end_time must be after start_time")


if __name__ == "__main__":
    unittest.main()
