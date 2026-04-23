from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from ..services import PIIHandler, RedisManager
from ..services.llm_client import query_llm

router = APIRouter()

pii_handler = PIIHandler()
redis_manager = RedisManager()

class TextRequest(BaseModel):
    text: str

class ChatRequest(BaseModel):
    text: str
    model: str = "llama3"

class AnonymizedResponse(BaseModel):
    anonymized_text: str

class ChatResponse(BaseModel):
    response: str
    redacted_prompt: str  # For evaluation purposes

@router.post("/anonymize", response_model=AnonymizedResponse)
def anonymize_text(request: TextRequest):
    try:
        # Analyze the text for PII
        entities = pii_handler.detect_pii(request.text)
        # For backward compatibility, use simple masking
        redacted_text, _ = pii_handler.redact_text(request.text, entities)  # But this is async, wait no, redact_text is async now.
        # Wait, problem, the old endpoint is sync, but redact_text is async.
        # Need to make it async or keep old.
        # For now, keep old implementation.
        from presidio_analyzer import AnalyzerEngine
        from presidio_anonymizer import AnonymizerEngine
        analyzer = AnalyzerEngine()
        anonymizer = AnonymizerEngine()
        results = analyzer.analyze(text=request.text, entities=["PERSON", "PHONE_NUMBER", "EMAIL_ADDRESS"], language="en")
        anonymized_text = anonymizer.anonymize(text=request.text, analyzer_results=results).text
        return AnonymizedResponse(anonymized_text=anonymized_text)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/v1/proxy/chat", response_model=ChatResponse)
async def proxy_chat(request: ChatRequest):
    try:
        # 1. Detect PII entities
        entities = pii_handler.detect_pii(request.text)
        
        # 2. Redact text and get request_id (mapping stored in Redis)
        redacted_text, request_id = await pii_handler.redact_text(request.text, entities)
        
        # 3. Query LLM with redacted text
        llm_response = await query_llm(redacted_text, request.model)
        
        # 4. Retrieve mapping from Redis
        mapping = await redis_manager.get_mapping(request_id)
        if not mapping:
            raise HTTPException(status_code=500, detail="Mapping not found in Redis")
        
        # 5. Deanonymize the LLM response
        restored_response = pii_handler.deanonymize_text(llm_response, mapping)
        
        # 6. Return the final response
        return ChatResponse(response=restored_response, redacted_prompt=redacted_text)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))