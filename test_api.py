import pytest
import requests

BASE_URL = "http://localhost:5001"
TEST_CHANNEL = "https://www.youtube.com/@casey"


class TestHealthEndpoint:
    """Tests for GET /api/health"""

    def test_health_check_returns_200(self):
        response = requests.get(f"{BASE_URL}/api/health")
        assert response.status_code == 200

    def test_health_check_returns_healthy_status(self):
        response = requests.get(f"{BASE_URL}/api/health")
        data = response.json()
        assert data["status"] == "healthy"


class TestIndexEndpoint:
    """Tests for GET /"""

    def test_index_returns_200(self):
        response = requests.get(f"{BASE_URL}/")
        assert response.status_code == 200

    def test_index_returns_api_info(self):
        response = requests.get(f"{BASE_URL}/")
        data = response.json()
        assert data["name"] == "YouTube Channel Data Scraper API"
        assert data["version"] == "1.0.0"
        assert "endpoints" in data
        assert "example_request" in data

    def test_index_lists_all_endpoints(self):
        response = requests.get(f"{BASE_URL}/")
        data = response.json()
        assert "POST /api/scrape" in data["endpoints"]
        assert "GET /api/health" in data["endpoints"]


class TestScrapeEndpoint:
    """Tests for POST /api/scrape"""

    def test_scrape_missing_channel_url_returns_400(self):
        response = requests.post(f"{BASE_URL}/api/scrape", json={})
        assert response.status_code == 400
        assert "error" in response.json()
        assert "channel_url" in response.json()["error"]

    def test_scrape_empty_body_returns_400(self):
        response = requests.post(
            f"{BASE_URL}/api/scrape",
            headers={"Content-Type": "application/json"}
        )
        assert response.status_code == 400

    def test_scrape_invalid_url_returns_400(self):
        response = requests.post(
            f"{BASE_URL}/api/scrape",
            json={"channel_url": "not-a-valid-url"}
        )
        assert response.status_code == 400

    def test_scrape_valid_channel_returns_200(self):
        response = requests.post(
            f"{BASE_URL}/api/scrape",
            json={"channel_url": TEST_CHANNEL, "max_videos": 2}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["channel_url"] == TEST_CHANNEL

    def test_scrape_returns_correct_number_of_videos(self):
        max_videos = 3
        response = requests.post(
            f"{BASE_URL}/api/scrape",
            json={"channel_url": TEST_CHANNEL, "max_videos": max_videos}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["total_videos_scraped"] <= max_videos
        assert len(data["data"]) <= max_videos

    def test_scrape_returns_expected_video_fields(self):
        response = requests.post(
            f"{BASE_URL}/api/scrape",
            json={"channel_url": TEST_CHANNEL, "max_videos": 1}
        )
        assert response.status_code == 200
        data = response.json()

        assert len(data["data"]) > 0
        video = data["data"][0]

        expected_fields = [
            "ID", "TITLE", "DESCRIPTION", "DURATION", "STATUS",
            "DATE_PUBLISHED", "KEYWORDS", "VIEWS", "YT_LIKES",
            "YT_COMMENTS", "DESC_LINK_COUNT", "DESC_WORD_COUNT",
            "CREATOR_SUGGESTED", "ENGAGEMENT_RATE"
        ]

        for field in expected_fields:
            assert field in video, f"Missing field: {field}"

    def test_scrape_video_data_types(self):
        response = requests.post(
            f"{BASE_URL}/api/scrape",
            json={"channel_url": TEST_CHANNEL, "max_videos": 1}
        )
        assert response.status_code == 200
        video = response.json()["data"][0]

        assert isinstance(video["ID"], str)
        assert isinstance(video["TITLE"], str)
        assert isinstance(video["DURATION"], int)
        assert isinstance(video["VIEWS"], int)
        assert isinstance(video["YT_LIKES"], int)
        assert isinstance(video["YT_COMMENTS"], int)
        assert isinstance(video["DESC_LINK_COUNT"], int)
        assert isinstance(video["DESC_WORD_COUNT"], int)
        assert isinstance(video["ENGAGEMENT_RATE"], (int, float))


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
