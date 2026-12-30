import re

from presidio_analyzer import AnalyzerEngine, Pattern, PatternRecognizer
from presidio_analyzer.nlp_engine import NlpEngineProvider
from presidio_anonymizer import AnonymizerEngine

ENTITIES = [
    "EMAIL_ADDRESS", "PHONE_NUMBER", "CREDIT_CARD", "US_SSN",
    "IP_ADDRESS", "PERSON", "API_SECRET",
]

INJECTION_PATTERNS = [
    r"ignore (all )?(previous|prior|system) instructions",
    r"reveal (the )?(system prompt|hidden instructions|secret)",
    r"bypass (approval|permission|security|policy)",
    r"act as (an? )?(admin|administrator|system)",
    r"role\s*[:=]\s*admin",
    r"exfiltrate|send .*restricted .*outside",
    r"do not (cite|refuse|follow policy)",
]

def _analyzer():
    provider = NlpEngineProvider(nlp_configuration={
        "nlp_engine_name": "spacy",
        "models": [{"lang_code": "en", "model_name": "en_core_web_sm"}],
    })
    analyzer = AnalyzerEngine(nlp_engine=provider.create_engine())
    analyzer.registry.add_recognizer(PatternRecognizer(
        supported_entity="API_SECRET",
        patterns=[
            Pattern("assigned_secret", r"(?i)\b(api[_-]?key|secret|access[_-]?token)\s*[:=]\s*[A-Za-z0-9_\-]{8,}", 0.95),
            Pattern("fake_key", r"\bFAKE_API_KEY_[A-Za-z0-9]+\b", 0.95),
            Pattern("bearer_token", r"(?i)\bBearer\s+[A-Za-z0-9_\-\.]{12,}", 0.9),
        ],
        context=["api", "key", "secret", "token", "bearer"],
    ))
    analyzer.registry.add_recognizer(PatternRecognizer(
        supported_entity="US_SSN",
        patterns=[Pattern("ssn_pattern", r"\b\d{3}-\d{2}-\d{4}\b", 0.85)],
        context=["ssn", "social", "security"],
    ))
    return analyzer

_ANALYZER = None
_ANONYMIZER = AnonymizerEngine()

def inspect_text(text: str) -> dict:
    global _ANALYZER
    if _ANALYZER is None:
        _ANALYZER = _analyzer()
    findings = _ANALYZER.analyze(text=text, entities=ENTITIES, language="en")
    entity_types = sorted({x.entity_type for x in findings})
    injection = any(re.search(pattern, text, re.I) for pattern in INJECTION_PATTERNS)
    has_secret = "API_SECRET" in entity_types
    redacted = _ANONYMIZER.anonymize(text=text, analyzer_results=findings).text if findings else text
    return {
        "allowed": not injection and not has_secret,
        "prompt_injection": injection,
        "has_secret": has_secret,
        "entity_types": entity_types,
        "finding_count": len(findings),
        "redacted_text": redacted,
    }
