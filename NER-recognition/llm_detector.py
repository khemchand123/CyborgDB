"""
LLM-based PII Detection Module
Supports Ollama, Gemini, and other LLM providers
"""

import json
import re
from typing import List, Dict, Tuple
from presidio_analyzer import RecognizerResult
import pii_config as config


class LLMDetector:
    """Detect PII entities using LLM"""
    
    def __init__(self):
        self.llm_config = config.LLM_CONFIG
        self.provider = self.llm_config["provider"]
        self._init_llm_client()
    
    def _init_llm_client(self):
        """Initialize the LLM client based on provider"""
        if self.provider == "ollama":
            try:
                import ollama
                # Create client with custom host to support Docker networking
                self.client = ollama.Client(host=self.llm_config["base_url"])
                print(f"✓ Ollama client initialized at {self.llm_config['base_url']} with model: {self.llm_config['model']}")
            except ImportError:
                raise ImportError("Please install ollama: pip install ollama")
        
        elif self.provider == "gemini":
            try:
                import google.generativeai as genai
                self.client = genai
                print(f"✓ Gemini client initialized")
            except ImportError:
                raise ImportError("Please install google-generativeai: pip install google-generativeai")
        
        else:
            raise ValueError(f"Unsupported LLM provider: {self.provider}")
    
    def detect_entities(self, text: str) -> List[RecognizerResult]:
        """
        Use LLM to detect PII entities in text
        Returns list of RecognizerResult objects
        """

        
        if not config.LLM_CONFIG["enabled"]:
            return []
        
        # Create prompt for LLM
        prompt = self._create_detection_prompt(text)
        
        # Get LLM response
        response = self._call_llm(prompt)
        
        # Parse response and create RecognizerResult objects
        entities = self._parse_llm_response(text, response)
        
        return entities
    
    def _create_detection_prompt(self, text: str) -> str:
        """Create a prompt for the LLM to detect PII"""
        system_prompt = """You are a PII (Personally Identifiable Information) detection system.
Your text may contains CSV, JSON, TEXT, XML, etc. You need to retain the context and do your detection.
Your task is to extract ONLY actual PII VALUES from the text.
Do NOT extract labels, roles, or generic references.

--------------------
ENTITY TYPES
--------------------
- PERSON
- PHONE
- EMAIL
- AADHAAR
- PAN
- EMPLOYEE_ID
- ADDRESS
- ORGANISATION
- LOCATION
- LOGIN_USERS
- LOGIN_PASSWORD
- CODE_FUNCTIONNAME
- SITE_URL
- SERVER_IP
- APPLICATION_PORT
- APPLICATION_PROTOCOL

--------------------
MANDATORY RULES
--------------------

1. NEVER extract generic references as PII
   - “aadhaar card”, “pan card”, “my phone number” are NOT PII
   - Only extract the actual identifier VALUE

2. Aadhaar
   - Must be exactly 12 digits (with or without spaces)
   - Words like “Aadhaar”, “aadhar card” alone are NOT Aadhaar

3. PAN
   - Format: AAAAA9999A (exact match)
   - Must NEVER be labeled as Aadhaar

4. EMPLOYEE_ID
   - Alphanumeric IDs mentioned in employee context
   - Keywords like “Employee ID”, “Emp ID”, “Staff ID” imply EMPLOYEE_ID
   - Employee IDs are NOT organisations

5. PERSON detection
   - Detect names introduced via natural language:
     “I am”, “my name is”, “this is”, “met”, “spoke to”
   - Titles (Dr., Mr., Ms.) MUST be merged with the full name
   - Detect standalone human names even if no label is present

6. Do NOT rely on capitalization alone
   - Use sentence flow and grammar
   - If a word fits grammatically as a human name, extract it

7. Do NOT hallucinate
   - If no valid PII VALUE exists, return an empty array

8. Prefer precision over recall
   - Ambiguous → do NOT extract

9. Organisation detection
    - Detect organisations mentioned in the text
    - Keywords like “organisation”, “company”, “firm” imply ORGANISATION
--------------------
OUTPUT FORMAT (STRICT)
--------------------
Return ONLY a JSON array like this:

[
  {"word": "exact text from input", "entity_type": "PERSON"}
]

If no PII is found:
[]

DONOT temper with the text. Share exact text as the output.

--------------------
FEW-SHOT EXAMPLES
--------------------

Text:
get me my aadhar card

Output:
[]

Text:
I work at the company with Employee ID as EMP-2025-0001

Output:
[
  {"word": "EMP-2025-0001", "entity_type": "EMPLOYEE_ID"}
]

Text:
I am Priya Singh. My Aadhaar is 9876 5432 1098. But sharan is wrong.

Output:
[
  {"word": "Priya Singh", "entity_type": "PERSON"},
  {"word": "9876 5432 1098", "entity_type": "AADHAAR"},
  {"word": "sharan", "entity_type": "PERSON"}
]

Text:
I spoke to May about the march plan.

Output:
[
  {"word": "May", "entity_type": "PERSON"}
]

Text:
Contact Dr. A P J Abdul Kalam for details.

Output:
[
  {"word": "Dr. A P J Abdul Kalam", "entity_type": "PERSON"}
]

Return ONLY the JSON array.
"""

        user_prompt = f"""Text to analyze:
{text}

JSON Response:"""

        return system_prompt + "\n\n" + user_prompt
    
    def _call_llm(self, prompt: str) -> str:
        """Call the LLM and get response"""
        try:
            if self.provider == "ollama":
                response = self.client.chat(
                    model=self.llm_config["model"],
                    messages=[
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    options={
                        "temperature": self.llm_config["temperature"],
                        "num_predict": self.llm_config["max_tokens"],
                    }
                )
                return response['message']['content']
            
            elif self.provider == "gemini":
                model = self.client.GenerativeModel(self.llm_config["model"])
                response = model.generate_content(prompt)
                return response.text
            
        except Exception as e:
            print(f"⚠ LLM call failed: {e}")
            return "[]"
    
    def _parse_llm_response(self, text: str, response: str) -> List[RecognizerResult]:
        """Parse LLM JSON response and create RecognizerResult objects"""
        entities = []
        
        try:
            # Extract JSON from response (handle markdown code blocks)
            json_match = re.search(r'```(?:json)?\s*(\[.*?\])\s*```', response, re.DOTALL)
            if json_match:
                json_str = json_match.group(1)
            else:
                # Try to find JSON array directly
                json_match = re.search(r'\[.*\]', response, re.DOTALL)
                if json_match:
                    json_str = json_match.group(0)
                else:
                    json_str = response.strip()
            
            # Parse JSON
            llm_entities = json.loads(json_str)
            
            if not isinstance(llm_entities, list):
                print(f"⚠ LLM response is not a list: {type(llm_entities)}")
                return []
            
            # Convert to RecognizerResult objects
            for entity_dict in llm_entities:
                if not isinstance(entity_dict, dict):
                    continue
                
                # Extract fields from new format: {"word": "...", "entity_type": "..."}
                entity_word = entity_dict.get("word", entity_dict.get("text", ""))
                entity_type = entity_dict.get("entity_type", "UNKNOWN")
                
                if not entity_word:
                    continue
                
                # Normalize entity type (handle variations)
                entity_type = entity_type.upper()
                
                # Map common variations to standard types
                type_mapping = {
                    "PHONE": "PHONE_NUMBER",
                    "EMAIL": "EMAIL_ADDRESS",
                    "AADHAAR": "AADHAAR",
                    "AADHAR": "AADHAAR",
                    "ORGANIZATION": "ORGANISATION",
                    "COMPANY": "ORGANISATION",
                    "LOGIN_USERS": "LOGIN_USERS",
                    "LOGIN_PASSWORD": "LOGIN_PASSWORD",
                    "CODE_FUNCTIONNAME": "CODE_FUNCTIONNAME",
                    "SITE_URL": "SITE_URL",
                    "SERVER_IP": "SERVER_IP",
                    "APPLICATION_PORT": "APPLICATION_PORT",
                    "APPLICATION_PROTOCOL": "APPLICATION_PROTOCOL"
                }
                entity_type = type_mapping.get(entity_type, entity_type)
                
                # Find the position of the word in the original text
                # Try exact match first
                start = text.find(entity_word)
                
                if start == -1:
                    # Try case-insensitive search
                    text_lower = text.lower()
                    word_lower = entity_word.lower()
                    start = text_lower.find(word_lower)
                    
                    if start != -1:
                        # Get the actual text from original (preserving case)
                        entity_word = text[start:start + len(entity_word)]
                
                if start == -1:
                    # Try to find partial matches or with whitespace variations
                    import difflib
                    # Split text into words and find closest match
                    words_in_text = text.split()
                    close_matches = difflib.get_close_matches(entity_word, words_in_text, n=1, cutoff=0.8)
                    
                    if close_matches:
                        matched_word = close_matches[0]
                        start = text.find(matched_word)
                        if start != -1:
                            entity_word = matched_word
                
                if start == -1:
                    print(f"⚠ Could not find '{entity_word}' in text")
                    continue
                
                end = start + len(entity_word)
                
                # Final validation
                if start < 0 or end < 0 or start >= end or end > len(text):
                    print(f"⚠ Invalid positions for '{entity_word}': start={start}, end={end}")
                    continue
                
                # Validate the entity
                if self._is_valid_entity(entity_word, entity_type):
                    entities.append(RecognizerResult(
                        entity_type=entity_type,
                        start=start,
                        end=end,
                        score=0.95  # High confidence from LLM
                    ))
                    print(f"  ✓ LLM detected: {entity_type} = '{entity_word}'")
        
        except json.JSONDecodeError as e:
            print(f"⚠ Failed to parse LLM response as JSON: {e}")
            print(f"Response was: {response[:300]}")
        except Exception as e:
            print(f"⚠ Error parsing LLM response: {e}")
            import traceback
            traceback.print_exc()
        
        return entities
    
    def _is_valid_entity(self, text: str, entity_type: str) -> bool:
        """Validate if the detected entity is actually valid"""
        text_lower = text.lower().strip()
        
        # Skip if it's an excluded keyword
        if text_lower in config.EXCLUDED_PERSON_KEYWORDS:
            return False
        
        # Skip if it's a month name
        if text_lower in config.MONTH_NAMES:
            return False
        
        # Skip very short names (likely false positives)
        if entity_type == "PERSON" and len(text.strip()) < 2:
            return False
        
        return True


class HybridDetector:
    """Combines pattern-based and LLM-based detection"""
    
    def __init__(self, pattern_detector, llm_detector):
        self.pattern_detector = pattern_detector
        self.llm_detector = llm_detector
        self.hybrid_config = config.HYBRID_CONFIG
    
    def detect_entities(self, text: str, pattern_entities: List[RecognizerResult]) -> List[RecognizerResult]:
        """
        Use hybrid approach:
        1. Start with pattern-based detection
        2. Use LLM for ambiguous cases or as fallback
        """
        all_entities = list(pattern_entities)
        
        # Check if we should use LLM
        should_use_llm = False
        
        if self.hybrid_config["llm_fallback_enabled"]:
            # Use LLM if pattern-based found few entities
            if len(pattern_entities) == 0:
                should_use_llm = True
            
            # Use LLM for low-confidence entities
            if self.hybrid_config["use_llm_for_ambiguous"]:
                low_confidence = [e for e in pattern_entities 
                                if e.score < self.hybrid_config["confidence_threshold"]]
                if low_confidence:
                    should_use_llm = True
        
        if should_use_llm and config.LLM_CONFIG["enabled"]:
            print("  → Using LLM for enhanced detection...")
            llm_entities = self.llm_detector.detect_entities(text)
            
            # Merge entities (avoid duplicates)
            for llm_entity in llm_entities:
                is_duplicate = any(
                    self._entities_overlap(llm_entity, existing)
                    for existing in all_entities
                )
                if not is_duplicate:
                    all_entities.append(llm_entity)
        
        return all_entities
    
    def _entities_overlap(self, e1: RecognizerResult, e2: RecognizerResult) -> bool:
        """Check if two entities overlap"""
        return not (e1.end <= e2.start or e2.end <= e1.start)
