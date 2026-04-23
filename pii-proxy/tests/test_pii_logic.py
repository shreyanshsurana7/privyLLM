import pytest
from app.services.pii_handler import PIIHandler


@pytest.mark.asyncio
async def test_redact_text_pii_replacement():
    """Test that redact_text correctly replaces PII with placeholders and stores mapping."""
    handler = PIIHandler()
    
    text = 'My name is John Doe and email is john@example.com'
    entities = handler.detect_pii(text)
    
    # Call redact_text
    redacted_text, request_id = await handler.redact_text(text, entities)
    
    # Assert that redacted text contains the expected placeholders
    assert '[PERSON_1]' in redacted_text
    assert '[EMAIL_ADDRESS_1]' in redacted_text
    
    # Retrieve the mapping from Redis
    mapping = await handler.redis_manager.get_mapping(request_id)
    
    # Assert that the mapping correctly pairs placeholders with original values
    assert mapping is not None
    assert mapping['[PERSON_1]'] == 'John Doe'
    assert mapping['[EMAIL_ADDRESS_1]'] == 'john@example.com'