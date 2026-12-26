"""
Unit tests for the FastAPI application.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from core.config import settings
from main import app, cors_origins_for


class TestMain:
    """
    Unit tests for main application initialization.
    """

    def test_app_is_fastapi_instance(self):
        """
        Test that the application is a FastAPI instance.
        """

        assert isinstance(app, FastAPI)

    def test_app_metadata(self):
        """
        Test FastAPI application metadata.
        """

        assert app.title == "DevFlow"
        assert app.version == "1.0.0"

    def test_api_router_is_included(self):
        """
        Test that the API router is included in the application.
        """

        assert len(app.routes) > 4

    def test_cors_origins_for_localhost_includes_loopback_twin(self):
        assert cors_origins_for("http://localhost:4200") == [
            "http://127.0.0.1:4200",
            "http://localhost:4200",
        ]

    def test_cors_origins_for_loopback_includes_localhost_twin(self):
        assert cors_origins_for("http://127.0.0.1:4200/") == [
            "http://127.0.0.1:4200",
            "http://localhost:4200",
        ]

    def test_cors_origins_for_remote_host_is_unchanged(self):
        assert cors_origins_for("https://app.example.com") == [
            "https://app.example.com",
        ]

    def test_cors_middleware_uses_frontend_url_origins(self):
        cors_middleware = next(
            middleware
            for middleware in app.user_middleware
            if middleware.cls is CORSMiddleware
        )
        assert cors_middleware.kwargs["allow_origins"] == cors_origins_for(
            settings.FRONTEND_URL
        )
