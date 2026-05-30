import pytest
from unittest.mock import patch
import requests
from utils.geo import detect_location, geocode_city


class TestGeo:
    @patch("utils.geo.requests.get")
    def test_detect_location_success(self, mock_get):
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.return_value = {
            "city": "New York",
            "latitude": "40.7128",
            "longitude": "-74.0060",
        }
        result = detect_location()
        assert result["city"] == "New York"
        assert result["loc"] == "40.7128,-74.0060"

    @patch("utils.geo.requests.get")
    def test_detect_location_fallback(self, mock_get):
        mock_get.return_value.status_code = 500
        result = detect_location()
        assert result == {"city": "", "loc": ""}

    @patch("utils.geo.requests.get")
    def test_detect_location_network_error(self, mock_get):
        mock_get.side_effect = requests.exceptions.ConnectionError("Network failure")
        result = detect_location()
        assert result == {"city": "", "loc": ""}

    @patch("utils.geo.requests.get")
    def test_detect_location_invalid_json(self, mock_get):
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.side_effect = ValueError("Invalid JSON")
        result = detect_location()
        assert result == {"city": "", "loc": ""}

    @patch("utils.geo.requests.get")
    def test_geocode_city_success(self, mock_get):
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.return_value = [
            {"lat": "40.7128", "lon": "-74.0060"}
        ]
        result = geocode_city("New York")
        assert result == "40.7128,-74.0060"

    @patch("utils.geo.requests.get")
    def test_geocode_city_not_found(self, mock_get):
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.return_value = []
        result = geocode_city("Nowhere")
        assert result is None

    @patch("utils.geo.requests.get")
    def test_geocode_city_network_error(self, mock_get):
        mock_get.side_effect = requests.exceptions.Timeout("Timed out")
        result = geocode_city("New York")
        assert result is None
