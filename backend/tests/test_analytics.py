"""Tests for the first-party analytics API."""
import unittest
from unittest.mock import Mock, patch

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api import analytics


class AnalyticsTest(unittest.TestCase):
    def setUp(self):
        app = FastAPI()
        app.include_router(analytics.router)
        self.client = TestClient(app)
        self.headers = {
            "Origin": "https://bettor.studio",
            "Sec-Fetch-Site": "same-origin",
            "X-Forwarded-For": "198.51.100.3, 8.8.8.8",
        }

    def test_minimal_pageview(self):
        reader = Mock()
        reader.get.return_value = {
            "country": {"iso_code": "US"},
            "subdivisions": [{"names": {"en": "California"}}],
            "city": {"names": {"en": "Mountain View"}},
            "location": {"latitude": 37.4, "longitude": -122.1},
        }
        with patch.object(analytics, "_geo_reader", return_value=reader), patch.object(
            analytics, "log_event"
        ) as log:
            response = self.client.post("/api/analytics/pageview?page=picks", headers=self.headers)
            self.assertEqual(response.status_code, 204)
            self.assertNotIn("set-cookie", response.headers)
            reader.get.assert_called_once_with("8.8.8.8")
            log.assert_called_once_with(
                analytics.logger, 20, "analytics_pageview",
                page="picks", country="US", region="California", city="Mountain View"
            )

    def test_privacy_signals_and_cross_origin(self):
        with patch.object(analytics, "log_event") as log:
            for override in [
                {"DNT": "1"},
                {"Sec-GPC": "1"},
                {"Origin": "https://example.org"},
                {"Sec-Fetch-Site": "cross-site"},
            ]:
                response = self.client.post(
                    "/api/analytics/pageview?page=picks",
                    headers={**self.headers, **override},
                )
                self.assertEqual(response.status_code, 204)
            log.assert_not_called()

    def test_unknown_location_and_allowlisted_pages(self):
        with patch.object(analytics, "_geo_reader", return_value=None), patch.object(
            analytics, "log_event"
        ) as log:
            response = self.client.post("/api/analytics/pageview?page=leagues", headers=self.headers)
            self.assertEqual(response.status_code, 204)
            self.assertEqual(log.call_args.kwargs, {
                "page": "leagues", "country": "Unknown", "region": "Unknown", "city": "Unknown"
            })
            response = self.client.post("/api/analytics/pageview?page=unsupported", headers=self.headers)
            self.assertEqual(response.status_code, 422)
            self.assertEqual(log.call_count, 1)


if __name__ == "__main__":
    unittest.main()
