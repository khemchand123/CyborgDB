"""
PII Tokenization Module
Replaces PII values with tokens from external API
"""

import requests
import json
from typing import Dict, Optional
import pii_config as config


class TokenizationService:
    """
    Service to tokenize PII values using external API
    Replaces actual PII with secure tokens
    """
    
    def __init__(self):
        self.api_url = config.TOKENIZATION_API_URL
        self.api_timeout = config.TOKENIZATION_API_TIMEOUT
        self.use_tokenization = config.ENABLE_TOKENIZATION
        self.cache = {}  # Cache tokens to avoid duplicate API calls
        
        if self.use_tokenization:
            print(f"✓ Tokenization service initialized: {self.api_url}")
    
    def get_token(self, pii_value: str, entity_type: str) -> str:
        """
        Get token for a PII value from the API
        
        Args:
            pii_value: The actual PII value (e.g., "9099999999")
            entity_type: Type of entity (e.g., "PHONE_NUMBER", "EMAIL")
        
        Returns:
            Token string (e.g., "phone_token_1") or default placeholder
        """
        # If tokenization is disabled, return default placeholder
        if not self.use_tokenization:
            return self._get_default_placeholder(entity_type)
        
        # Check cache first
        cache_key = f"{entity_type}:{pii_value}"
        if cache_key in self.cache:
            return self.cache[cache_key]
        
        # Call API to get token
        try:
            token = self._call_tokenization_api(pii_value)
            
            if token:
                # Cache the token
                self.cache[cache_key] = token
                print(f"  ✓ Tokenized {entity_type}: {pii_value[:4]}... → {token}")
                return token
            else:
                # API call failed, use default
                default = self._get_default_placeholder(entity_type)
                print(f"  ⚠ Tokenization failed for {entity_type}, using default: {default}")
                return default
                
        except Exception as e:
            print(f"  ⚠ Tokenization error for {entity_type}: {e}")
            return self._get_default_placeholder(entity_type)
    
    def _call_tokenization_api(self, pii_value: str) -> Optional[str]:
        """
        Call the tokenization API
        
        Args:
            pii_value: The PII value to tokenize
        
        Returns:
            Token string if successful, None otherwise
        """
        try:
            # Prepare request
            payload = {"pii": pii_value}
            headers = {"Content-Type": "application/json"}
            
            # Make API call
            response = requests.post(
                self.api_url,
                json=payload,
                headers=headers,
                timeout=self.api_timeout
            )
            
            # Check response
            if response.status_code == 200:
                data = response.json()
                
                # Validate response structure
                if data.get("code") == 200 and "token" in data:
                    token = data["token"]
                    confidence = data.get("confidence", 0.0)
                    
                    # Log details if in debug mode
                    if config.DEBUG_MODE:
                        print(f"    API Response: token={token}, confidence={confidence}")
                    
                    return token
                else:
                    print(f"    ⚠ Invalid API response: {data}")
                    return None
            else:
                print(f"    ⚠ API returned status {response.status_code}")
                return None
                
        except Exception as e:
            print(f"    ⚠ API call error: {e}")
            # Fallback to curl for any error
            return self._call_tokenization_api_curl(pii_value)

    def _call_tokenization_api_curl(self, pii_value: str) -> Optional[str]:
        """
        Fallback method using curl via subprocess
        """
        import subprocess
        import json
        
        try:
            if config.DEBUG_MODE:
                print(f"    Attempting curl fallback for {pii_value}...")
                
            cmd = [
                "curl", "-X", "POST", self.api_url,
                "-H", "Content-Type: application/json",
                "-d", json.dumps({"pii": pii_value}),
                "-s"  # silent
            ]
            
            result = subprocess.run(
                cmd, 
                capture_output=True, 
                text=True, 
                timeout=self.api_timeout
            )
            
            if result.returncode == 0 and result.stdout:
                data = json.loads(result.stdout)
                if data.get("code") == 200 and "token" in data:
                    token = data["token"]
                    if config.DEBUG_MODE:
                        print(f"    Curl Response: token={token}")
                    return token
            
            print(f"    ⚠ Curl fallback failed: {result.stderr}")
            return None
            
        except Exception as e:
            print(f"    ⚠ Curl fallback error: {e}")
            return None
    
    def _get_default_placeholder(self, entity_type: str) -> str:
        """
        Get default placeholder when tokenization fails
        
        Args:
            entity_type: Type of entity
        
        Returns:
            Default placeholder string
        """
        # Map entity types to default placeholders
        defaults = {
            "PHONE_NUMBER": config.ANONYMIZATION_OPERATORS.get("PHONE_NUMBER", {}).get("params", {}).get("new_value", "[PHONE]"),
            "EMAIL_ADDRESS": config.ANONYMIZATION_OPERATORS.get("EMAIL_ADDRESS", {}).get("params", {}).get("new_value", "[EMAIL]"),
            "AADHAAR": config.ANONYMIZATION_OPERATORS.get("AADHAAR", {}).get("params", {}).get("new_value", "[AADHAR]"),
            "PAN": config.ANONYMIZATION_OPERATORS.get("PAN", {}).get("params", {}).get("new_value", "[PAN]"),
            "EMPLOYEE_ID": config.ANONYMIZATION_OPERATORS.get("EMPLOYEE_ID", {}).get("params", {}).get("new_value", "[EMP_ID]"),
            "PERSON": "[PERSON]",
            "ADDRESS": "[ADDRESS]",
            "ORGANISATION": "[ORG]",
            "LOCATION": "[LOCATION]",
        }
        
        return defaults.get(entity_type, f"[{entity_type}]")
    
    def clear_cache(self):
        """Clear the token cache"""
        self.cache.clear()
        print("✓ Token cache cleared")
    
    def get_cache_stats(self) -> Dict:
        """Get cache statistics"""
        return {
            "cached_tokens": len(self.cache),
            "cache_keys": list(self.cache.keys())
        }


class TokenizedAnonymizer:
    """
    Custom anonymizer that uses tokenization instead of simple replacement
    """
    
    def __init__(self):
        self.tokenization_service = TokenizationService()
    
    def anonymize_with_tokens(self, text: str, entities: list) -> Dict:
        """
        Anonymize text by replacing PII with tokens from API
        
        Args:
            text: Original text
            entities: List of RecognizerResult objects
        
        Returns:
            Dictionary with anonymized text and token mapping
        """
        if not entities:
            return {
                "anonymized_text": text,
                "token_mapping": {},
                "entities_tokenized": 0
            }
        
        # Sort entities by position (reverse order to maintain positions)
        sorted_entities = sorted(entities, key=lambda e: e.start, reverse=True)
        
        anonymized_text = text
        token_mapping = {}
        
        for entity in sorted_entities:
            # Extract the PII value
            pii_value = text[entity.start:entity.end]
            entity_type = entity.entity_type
            
            # Get token from API
            token = self.tokenization_service.get_token(pii_value, entity_type)
            
            # Replace in text
            anonymized_text = (
                anonymized_text[:entity.start] + 
                token + 
                anonymized_text[entity.end:]
            )
            
            # Store mapping
            token_mapping[token] = {
                "original_value": pii_value,
                "entity_type": entity_type,
                "position": (entity.start, entity.end),
                "confidence": entity.score
            }
        
        return {
            "anonymized_text": anonymized_text,
            "token_mapping": token_mapping,
            "entities_tokenized": len(sorted_entities)
        }
    
    def get_cache_stats(self) -> Dict:
        """Get tokenization cache statistics"""
        return self.tokenization_service.get_cache_stats()
    
    def clear_cache(self):
        """Clear tokenization cache"""
        self.tokenization_service.clear_cache()


# if __name__ == "__main__":
#     # Simple Entity class for testing
#     class Entity:
#         def __init__(self, start, end, entity_type, score):
#             self.start = start
#             self.end = end
#             self.entity_type = entity_type
#             self.score = score
    
#     # Example usage of TokenizationService
#     service = TokenizationService()
#     pii_value = "9099999999"
#     entity_type = "PHONE_NUMBER"
    
#     token = service.get_token(pii_value, entity_type)
#     print(f"Generated token: {token}")
    
#     # Example usage of TokenizedAnonymizer
#     anonymizer = TokenizedAnonymizer()
#     text = "Call me at 9099999999 or email me at ram."
#     entities = [
#         Entity(start=11, end=21, entity_type="PHONE_NUMBER", score=0.95),
#         Entity(start=37, end=40, entity_type="PERSON", score=0.90),
#     ]
#     anonymized_result = anonymizer.anonymize_with_tokens(text, entities)
#     print(f"Anonymized text: {anonymized_result['anonymized_text']}")
#     print(f"Token mapping: {anonymized_result['token_mapping']}")
