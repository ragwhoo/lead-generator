import pytest
from scraper.engine import ScraperEngine


class TestScraperEngine:
    def test_engine_instantiation(self):
        engine = ScraperEngine(headless=True)
        assert engine is not None
        assert engine.headless is True

    def test_stop_flag(self):
        engine = ScraperEngine()
        assert engine._should_stop is False
        engine.stop()
        assert engine._should_stop is True
