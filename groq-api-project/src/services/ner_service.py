"""
NER Service Client
Calls the NER PII Filter API to sanitize text before sending to Groq
"""

import os
import requests
from typing import Dict, Optional


class NerService:
    def __init__(self, ner_api_url: Optional[str] = None):
        """
        Initialize NER service client
        
        Args:
            ner_api_url: URL of the NER API (default: from env or http://pii-filter:5000)
        """
        self.ner_api_url = ner_api_url or os.getenv("NER_API_URL", "http://pii-filter:5000")
        self.enabled = os.getenv("NER_ENABLED", "true").lower() == "true"
        print(f"NER Service initialized: {self.ner_api_url} (enabled: {self.enabled})")
    
    def filter_pii(self, text: str, user_id: Optional[str] = None) -> Dict:
        """
        Filter PII from text using the NER API
        
        Args:
            text: Text to filter
            user_id: Optional user identifier
        
        Returns:
            Dictionary with filtered_text and metadata
        """
        if not self.enabled:
            print("⚠ NER Service disabled, returning original text")
            return {
                "success": True,
                "filtered_text": text,
                "original_text": text,
                "entities_removed": 0,
                "ner_used": False
            }
        
        try:
            payload = {"text": text}
            if user_id:
                payload["user_id"] = user_id
            
            response = requests.post(
                f"{self.ner_api_url}/filter",
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                print(f"✓ NER filtered text: removed {result.get('entities_removed', 0)} entities")
                return {
                    "success": True,
                    "filtered_text": result.get("filtered_text", text),
                    "original_text": result.get("original_text", text),
                    "entities_removed": result.get("entities_removed", 0),
                    "entities": result.get("entities", []),
                    "detection_strategy": result.get("detection_strategy"),
                    "ner_used": True
                }
            else:
                print(f"⚠ NER API error (status {response.status_code}): {response.text}")
                return {
                    "success": False,
                    "filtered_text": text,
                    "original_text": text,
                    "entities_removed": 0,
                    "error": f"NER API returned status {response.status_code}",
                    "ner_used": False
                }
        
        except requests.exceptions.Timeout:
            print("⚠ NER API timeout, using original text")
            return {
                "success": False,
                "filtered_text": text,
                "original_text": text,
                "entities_removed": 0,
                "error": "NER API timeout",
                "ner_used": False
            }
        except requests.exceptions.ConnectionError:
            print(f"⚠ Cannot connect to NER API at {self.ner_api_url}")
            return {
                "success": False,
                "filtered_text": text,
                "original_text": text,
                "entities_removed": 0,
                "error": "Cannot connect to NER API",
                "ner_used": False
            }
        except Exception as e:
            print(f"⚠ NER service error: {e}")
            return {
                "success": False,
                "filtered_text": text,
                "original_text": text,
                "entities_removed": 0,
                "error": str(e),
                "ner_used": False
            }
    
    def health_check(self) -> bool:
        """Check if NER API is healthy"""
        try:
            response = requests.get(
                f"{self.ner_api_url}/health",
                timeout=5
            )
            return response.status_code == 200
        except Exception as e:
            print(f"⚠ NER health check failed: {e}")
            return False
