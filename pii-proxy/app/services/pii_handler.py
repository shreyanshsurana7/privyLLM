from typing import List, Dict, Any, Tuple
from collections import defaultdict
import uuid
import re

from .storage import RedisManager

from presidio_analyzer import AnalyzerEngine
from presidio_analyzer.nlp_engine import SpacyNlpEngine


class PIIHandler:
    def __init__(self):
        # Initialize SpaCy NLP engine with en_core_web_lg model
        nlp_engine = SpacyNlpEngine(models={"en": "en_core_web_lg"})
        self.analyzer = AnalyzerEngine(nlp_engine=nlp_engine)
        self.redis_manager = RedisManager()

    def detect_pii(self, text: str) -> List[Dict[str, Any]]:
        """
        Detect PII entities in the given text.
        Returns a list of detected entities with their types, positions, and confidence scores.
        """
        results = self.analyzer.analyze(
            text=text,
            entities=["PERSON", "EMAIL_ADDRESS", "PHONE_NUMBER", "US_SSN"],
            language="en"
        )
        return [
            {
                "entity_type": result.entity_type,
                "start": result.start,
                "end": result.end,
                "score": result.score
            }
            for result in results
        ]

    async def redact_text(self, text: str, entities: List[Dict[str, Any]]) -> Tuple[str, str]:
        """
        Redact PII entities in the text using placeholder format [TYPE_INDEX].
        Stores the placeholder-to-original mapping in Redis and returns the request_id.
        Returns a tuple of (redacted_text, request_id).
        """
        redacted_text = text
        mapping = {}
        counters = defaultdict(int)
        
        # Sort entities by start position in reverse order to avoid index shifting issues
        sorted_entities = sorted(entities, key=lambda x: x['start'], reverse=True)
        
        for entity in sorted_entities:
            start = entity['start']
            end = entity['end']
            entity_type = entity['entity_type']
            original_value = text[start:end]
            
            counters[entity_type] += 1
            placeholder = f"[{entity_type}_{counters[entity_type]}]"
            
            # Replace the entity with the placeholder
            redacted_text = redacted_text[:start] + placeholder + redacted_text[end:]
            
            # Store the mapping
            mapping[placeholder] = original_value
        
        # Generate unique request_id
        request_id = str(uuid.uuid4())
        
        # Store mapping in Redis
        await self.redis_manager.set_mapping(request_id, mapping)
        
        return redacted_text, request_id

    def deanonymize_text(self, text: str, mapping: Dict[str, str]) -> str:
        """
        Deanonymize text by replacing placeholders with original values from the mapping.
        Handles slight formatting variations that might be introduced by LLMs.
        """
        deanonymized_text = text
        for placeholder, original_value in mapping.items():
            # Extract the core part of the placeholder (e.g., 'PERSON_1' from '[PERSON_1]')
            core = placeholder[1:-1]  # Remove brackets
            # Create a regex pattern that allows for optional spaces around the brackets and core
            pattern = r'\[\s*' + re.escape(core) + r'\s*\]'
            deanonymized_text = re.sub(pattern, original_value, deanonymized_text)
        return deanonymized_text