"""
Tests for LLM Service error handling and retry logic
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
import time

# Try to import openai exceptions, skip tests if not available
try:
    from openai import OpenAIError, APITimeoutError, RateLimitError, APIConnectionError
    from app.services.llm_service import LLMService, llm_service
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    pytestmark = pytest.mark.skip(reason="OpenAI package not installed")


class TestLLMServiceErrorHandling:
    """Test error handling and retry mechanisms in LLM service."""
    
    def test_timeout_retry_logic(self):
        """Test that timeout errors trigger retry logic."""
        service = LLMService()
        
        # Mock the OpenAI client
        mock_client = Mock()
        service.client = mock_client
        
        # Simulate timeout on first two attempts, success on third
        mock_client.chat.completions.create.side_effect = [
            APITimeoutError("Request timed out"),
            APITimeoutError("Request timed out"),
            Mock(
                choices=[Mock(message=Mock(content='{"extracted_data": {}, "clarification_needed": false, "confidence": 0.5}'))],
                usage=Mock(prompt_tokens=10, completion_tokens=20, total_tokens=30)
            )
        ]
        
        # Should succeed after retries
        result = service.extract_wedding_data("Test prompt")
        
        # Verify it was called 3 times
        assert mock_client.chat.completions.create.call_count == 3
        assert result is not None
        assert "extracted_data" in result
    
    def test_rate_limit_retry_logic(self):
        """Test that rate limit errors trigger retry with longer delays."""
        service = LLMService()
        
        # Mock the OpenAI client
        mock_client = Mock()
        service.client = mock_client
        
        # Create a proper RateLimitError with required arguments
        mock_response = Mock()
        mock_response.status_code = 429
        rate_limit_error = RateLimitError(
            message="Rate limit exceeded",
            response=mock_response,
            body={"error": {"message": "Rate limit exceeded"}}
        )
        
        # Simulate rate limit on first attempt, success on second
        mock_client.chat.completions.create.side_effect = [
            rate_limit_error,
            Mock(
                choices=[Mock(message=Mock(content='{"extracted_data": {}, "clarification_needed": false, "confidence": 0.5}'))],
                usage=Mock(prompt_tokens=10, completion_tokens=20, total_tokens=30)
            )
        ]
        
        # Should succeed after retry
        result = service.extract_wedding_data("Test prompt")
        
        # Verify it was called 2 times
        assert mock_client.chat.completions.create.call_count == 2
        assert result is not None
    
    def test_connection_error_retry_logic(self):
        """Test that connection errors trigger retry logic."""
        service = LLMService()
        
        # Mock the OpenAI client
        mock_client = Mock()
        service.client = mock_client
        
        # Create a proper APIConnectionError with required arguments
        connection_error = APIConnectionError(request=Mock())
        
        # Simulate connection error on first attempt, success on second
        mock_client.chat.completions.create.side_effect = [
            connection_error,
            Mock(
                choices=[Mock(message=Mock(content='{"extracted_data": {}, "clarification_needed": false, "confidence": 0.5}'))],
                usage=Mock(prompt_tokens=10, completion_tokens=20, total_tokens=30)
            )
        ]
        
        # Should succeed after retry
        result = service.extract_wedding_data("Test prompt")
        
        # Verify it was called 2 times
        assert mock_client.chat.completions.create.call_count == 2
        assert result is not None
    
    def test_max_retries_exhausted(self):
        """Test that after max retries, the error is raised."""
        service = LLMService()
        
        # Mock the OpenAI client
        mock_client = Mock()
        service.client = mock_client
        
        # Simulate timeout on all attempts
        mock_client.chat.completions.create.side_effect = APITimeoutError("Request timed out")
        
        # Should raise OpenAIError after exhausting retries
        with pytest.raises(OpenAIError):
            service.extract_wedding_data("Test prompt")
        
        # Verify it was called MAX_RETRIES times
        assert mock_client.chat.completions.create.call_count == 3
    
    def test_no_api_key_configured(self):
        """Test that ValueError is raised when API key is not configured."""
        service = LLMService()
        service.client = None
        
        # Should raise ValueError
        with pytest.raises(ValueError, match="OpenAI API key not configured"):
            service.extract_wedding_data("Test prompt")
    
    def test_json_decode_error_fallback(self):
        """Test that JSON decode errors return a fallback response."""
        service = LLMService()
        
        # Mock the OpenAI client
        mock_client = Mock()
        service.client = mock_client
        
        # Simulate invalid JSON response
        mock_client.chat.completions.create.return_value = Mock(
            choices=[Mock(message=Mock(content='Invalid JSON'))],
            usage=Mock(prompt_tokens=10, completion_tokens=20, total_tokens=30)
        )
        
        # Should return fallback response instead of raising error
        result = service.extract_wedding_data("Test prompt")
        
        assert result is not None
        assert result["clarification_needed"] is True
        assert result["confidence"] == 0.0
        assert "rephrase" in result["clarification_question"].lower()
    
    def test_timeout_configuration(self):
        """Test that timeout is properly configured."""
        # Create a new service instance
        with patch('app.services.llm_service.settings') as mock_settings:
            mock_settings.OPENAI_API_KEY = "test-key"
            
            with patch('app.services.llm_service.OpenAI') as mock_openai:
                service = LLMService()
                
                # Verify OpenAI was initialized with timeout
                mock_openai.assert_called_once()
                call_kwargs = mock_openai.call_args[1]
                assert 'timeout' in call_kwargs
                assert call_kwargs['timeout'] == 30
    
    def test_logging_on_success(self, caplog):
        """Test that successful requests are logged."""
        service = LLMService()
        
        # Mock the OpenAI client
        mock_client = Mock()
        service.client = mock_client
        
        mock_client.chat.completions.create.return_value = Mock(
            choices=[Mock(message=Mock(content='{"extracted_data": {"groom_name": "John"}, "clarification_needed": false, "confidence": 0.9}'))],
            usage=Mock(prompt_tokens=10, completion_tokens=20, total_tokens=30)
        )
        
        # Execute
        with caplog.at_level("INFO"):
            result = service.extract_wedding_data("Test prompt")
        
        # Verify logging occurred
        assert any("Starting LLM extraction" in record.message for record in caplog.records)
        assert any("Received response from OpenAI" in record.message for record in caplog.records)
        assert any("Token usage" in record.message for record in caplog.records)
        assert any("Extraction successful" in record.message for record in caplog.records)
    
    def test_logging_on_retry(self, caplog):
        """Test that retry attempts are logged."""
        service = LLMService()
        
        # Mock the OpenAI client
        mock_client = Mock()
        service.client = mock_client
        
        # Simulate timeout on first attempt, success on second
        mock_client.chat.completions.create.side_effect = [
            APITimeoutError("Request timed out"),
            Mock(
                choices=[Mock(message=Mock(content='{"extracted_data": {}, "clarification_needed": false, "confidence": 0.5}'))],
                usage=Mock(prompt_tokens=10, completion_tokens=20, total_tokens=30)
            )
        ]
        
        # Execute
        with caplog.at_level("INFO"):
            result = service.extract_wedding_data("Test prompt")
        
        # Verify retry logging occurred
        assert any("timed out" in record.message.lower() for record in caplog.records)
        assert any("retrying" in record.message.lower() for record in caplog.records)

