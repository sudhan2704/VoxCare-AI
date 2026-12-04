import pytest
from app.services.ai_service import (
    analyze_transcript_with_ai, CallAIAnalysis
)
from unittest.mock import MagicMock, patch

def test_empty_transcript():
    with pytest.raises(ValueError):
        analyze_transcript_with_ai("")

def test_whitespace_transcript():
    with pytest.raises(ValueError):
        analyze_transcript_with_ai("    ")

def test_missing_api_key(monkeypatch):
    monkeypatch.setattr("app.config.settings.OPENAI_API_KEY",None)
    with pytest.raises(ValueError):
        analyze_transcript_with_ai("This is a valid transcript.")

def test_successful_analysis(monkeypatch):
    mock_client = MagicMock()
    mock_analysis = CallAIAnalysis(
    summary="Customer requested appointment information",
    customer_intent="information_request",
    sentiment="neutral",
    follow_up_required=False
)

    mock_client.responses.parse.return_value.output_parsed = mock_analysis

    monkeypatch.setattr(
    "app.services.ai_service.OpenAI",
    lambda **kwargs: mock_client
)
    monkeypatch.setattr(
    "app.config.settings.OPENAI_API_KEY",
    "test-api-key"
)
    result = analyze_transcript_with_ai(
    "Customer requested appointment information"
)
    assert result["summary"] == "Customer requested appointment information"
    assert result["customer_intent"] == "information_request"


