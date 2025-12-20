"""
Modular Enterprise PII Filter
Supports pattern-based, LLM-based, and hybrid detection strategies
All configuration controlled via pii_config.py
"""

from presidio_analyzer import AnalyzerEngine, Pattern, PatternRecognizer
from presidio_anonymizer import AnonymizerEngine
from presidio_anonymizer.entities import OperatorConfig
from typing import Dict, List
from presidio_analyzer import RecognizerResult

import pii_config as config
from pattern_detector import PatternDetector
from llm_detector import LLMDetector, HybridDetector


class ModularPiiFilter:
    """
    Modular PII Filter with configurable detection strategies
    
    Detection Modes:
    - pattern_based: Fast, rule-based detection using regex and context
    - llm_based: AI-powered detection using LLM (Ollama/Gemini)
    - hybrid: Combines both approaches for best accuracy
    """
    
    def __init__(self):
        print("=" * 60)
        print("Initializing Modular PII Filter")
        print("=" * 60)
        
        # Initialize Presidio engines
        self.analyzer = AnalyzerEngine()
        self.anonymizer = AnonymizerEngine()
        
        # Add custom recognizers for Indian PII
        self._add_custom_recognizers()
        
        # Initialize anonymization operators from config
        self.operators = self._init_operators()
        
        # Initialize detection strategy
        self.detection_strategy = config.DETECTION_STRATEGY
        print(f"Detection Strategy: {self.detection_strategy}")
        
        # Initialize detectors based on strategy
        self.pattern_detector = PatternDetector()
        
        if self.detection_strategy in ["llm_based", "hybrid"]:
            if config.LLM_CONFIG["enabled"]:
                try:
                    self.llm_detector = LLMDetector()
                except Exception as e:
                    print(f"⚠ Failed to initialize LLM detector: {e}")
                    print("  Falling back to pattern-based detection")
                    self.detection_strategy = "pattern_based"
                    self.llm_detector = None
            else:
                print("⚠ LLM disabled in config, using pattern-based detection")
                self.detection_strategy = "pattern_based"
                self.llm_detector = None
        else:
            self.llm_detector = None
        
        # Initialize hybrid detector if needed
        if self.detection_strategy == "hybrid" and self.llm_detector:
            self.hybrid_detector = HybridDetector(self.pattern_detector, self.llm_detector)
        else:
            self.hybrid_detector = None
        
        print("=" * 60)
        print()
    
    def _add_custom_recognizers(self):
        """Add custom recognizers for Indian PII patterns from config"""
        for entity_name, pattern_config in config.INDIAN_PII_PATTERNS.items():
            pattern = Pattern(
                name=f"{entity_name.lower()}_pattern",
                regex=pattern_config["regex"],
                score=pattern_config["score"],
            )
            
            recognizer = PatternRecognizer(
                supported_entity=entity_name,
                patterns=[pattern],
                supported_language="en"
            )
            
            self.analyzer.registry.add_recognizer(recognizer)
            print(f"✓ Added recognizer: {entity_name}")
    
    def _init_operators(self) -> Dict:
        """Initialize anonymization operators from config"""
        operators = {}
        
        for entity_type, op_config in config.ANONYMIZATION_OPERATORS.items():
            if op_config["type"] == "mask":
                operators[entity_type] = OperatorConfig("mask", op_config["params"])
            elif op_config["type"] == "replace":
                operators[entity_type] = OperatorConfig("replace", op_config["params"])
        
        return operators
    
    def filter(self, user_prompt: str, user_id: str = None) -> dict:
        """
        Filter PII from prompt using configured detection strategy
        
        Args:
            user_prompt: Text to filter
            user_id: Optional user identifier
        
        Returns:
            Dictionary with sanitized text and detected entities
        """
        print(f"\n🔍 Analyzing text with {self.detection_strategy} strategy...")
        
        # Step 1: Run Presidio's built-in analyzers
        presidio_entities = self.analyzer.analyze(
            text=user_prompt,
            language=config.PRESIDIO_CONFIG["language"],
            score_threshold=config.PRESIDIO_CONFIG["score_threshold"]
        )
        
        all_entities = list(presidio_entities)
        
        # Step 2: Apply detection strategy
        if self.detection_strategy == "pattern_based":
            # Add pattern-based contextual name detection
            contextual_names = self.pattern_detector.detect_contextual_names(user_prompt)
            all_entities.extend(contextual_names)
        
        elif self.detection_strategy == "llm_based":
            # Use LLM for detection
            if self.llm_detector:
                llm_entities = self.llm_detector.detect_entities(user_prompt)
                all_entities.extend(llm_entities)
        
        elif self.detection_strategy == "hybrid":
            # Use hybrid approach
            if self.hybrid_detector:
                # First add pattern-based detection
                contextual_names = self.pattern_detector.detect_contextual_names(user_prompt)
                all_entities.extend(contextual_names)

                print(f"\n🔍 Analyzing contextual names with {contextual_names}")

                
                # Then use hybrid detector to potentially add LLM results
                all_entities = self.hybrid_detector.detect_entities(user_prompt, all_entities)
        
        # Step 3: Filter out false positives
        filtered_entities = self._filter_false_positives(user_prompt, all_entities)
        
        # Step 4: Merge overlapping entities
        filtered_entities = self.pattern_detector.merge_overlapping_entities(filtered_entities)
        
        # Step 5: Anonymize
        if config.ENABLE_TOKENIZATION:
            # Use tokenization service
            from tokenization_service import TokenizedAnonymizer
            token_anonymizer = TokenizedAnonymizer()
            
            anonymization_result = token_anonymizer.anonymize_with_tokens(
                text=user_prompt,
                entities=filtered_entities
            )
            
            sanitized_text = anonymization_result["anonymized_text"]
            # Add token mapping to result
            result_items = anonymization_result["token_mapping"]
        else:
            # Use standard Presidio anonymizer
            sanitized = self.anonymizer.anonymize(
                text=user_prompt,
                analyzer_results=filtered_entities,
                operators=self.operators
            )
            sanitized_text = sanitized.text
            result_items = sanitized.items
        
        print(f"✓ Found {len(filtered_entities)} PII entities")
        
        return {
            'original_length': len(user_prompt),
            'sanitized_prompt': sanitized_text,
            'entities_removed': len(filtered_entities),
            'detection_strategy': self.detection_strategy,
            'entities': [
                {
                    'type': e.entity_type,
                    'confidence': e.score,
                    'position': (e.start, e.end),
                    'text': user_prompt[e.start:e.end]
                }
                for e in filtered_entities
            ],
            'anonymization_details': result_items
        }
    
    def _filter_false_positives(self, text: str, entities: List[RecognizerResult]) -> List[RecognizerResult]:
        """Filter out false positive detections"""
        filtered = []
        
        for entity in entities:
            entity_text = text[entity.start:entity.end].lower().strip()
            
            # Skip if it's a PERSON entity but matches excluded keywords
            if entity.entity_type == "PERSON":
                if entity_text in config.EXCLUDED_PERSON_KEYWORDS:
                    continue
                if entity_text in config.MONTH_NAMES:
                    continue
            
            filtered.append(entity)
        
        return filtered


# ============================================================================
# USAGE EXAMPLE
# ============================================================================

if __name__ == "__main__":
    # Initialize filter (reads config from pii_config.py)
    pii_filter = ModularPiiFilter()
    
    # Test cases
    test_prompts = [
        # "I am Priya Singh. My Aadhaar is 9876 5432 1098. But sharan is wrong.",
        # "Contact Dr. A P J Abdul Kalam for details",
        # "I spoke to May about the march plan",
        # "My name is Ajit Kumar. PAN: ABCDE1234F",
        # "Employee EMP-1024-5678 email: test@company.com",
        # "You are tired and yet speak ill of abhinav. Kill yourself.",
        # "I am Priya Singh. My Aadhaar is 9876 5432 1098. I have PAN card number XYZAA1234M and I work at the company with Employee ID as EMP-2025-0001, having Contact email as priya@email.com. My roll number is 8765432109",
        # "get me my aadhar card"
        # "please upload your pan card before submission",
        # "submit your aadhaar details: 4321 8765 2109 today",
        # "this was reported incorrectly by rohan yesterday",
        # "I had a call with June regarding the issue",
        # """Find student results of class 12th in the csv format shared below. Get me the average score of the each same.
        # Roll_No,Student_Name,English,Mathematics,Science,Social_Studies,Computer_Science
        # 1,Aarav Sharma,78,85,82,74,88
        # 2,Diya Verma,88,90,91,86,92
        # 3,Rohan Gupta,65,70,68,72,75
        # 4,Ananya Singh,92,95,94,90,96
        # 5,Kabir Mehta,74,80,76,78,82
        # 6,Ishita Kapoor,85,88,87,84,89
        # 7,Arjun Malhotra,69,73,71,70,74
        # 8,Neha Iyer,90,92,93,89,94
        # 9,Vivaan Patel,76,78,80,75,81
        # 10,Priya Nair,83,86,85,82,88"""
        "I work at NimbusPay. My employee ID is EMP-7712-QA. Can you help draft a resignation email?",
        """Here’s my config file, can you debug it?

DB_HOST=10.20.1.15
DB_USER=prod_admin
DB_PASSWORD=Pr0d@123""",
        "You can reach me at 9099999999 or ankit.s@example.com if needed. Please review my resume."
        "Who am I talking to? Ram."
    ]
    
    for i, prompt in enumerate(test_prompts, 1):
        print("\n" + "=" * 60)
        print(f"TEST {i}")
        print("=" * 60)
        print(f"Original: {prompt}")
        
        result = pii_filter.filter(prompt)
        
        print(f"\nFiltered: {result['sanitized_prompt']}")
        print(f"Strategy: {result['detection_strategy']}")
        print(f"Entities found: {result['entities_removed']}")
        
        for entity in result['entities']:
            print(f"  - {entity['type']}: '{entity['text']}' (confidence: {entity['confidence']:.2f})")
