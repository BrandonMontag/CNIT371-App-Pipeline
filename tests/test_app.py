import os
import sys

sys.path.insert(0, os.path.abspath("app"))
import app


def test_health_payload_structure():
    payload = app.get_health_payload()
    assert payload["status"] == "healthy"
    assert payload["version"] == app.APP_VERSION
    assert isinstance(payload["host"], str)
