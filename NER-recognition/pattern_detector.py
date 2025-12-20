"""
Pattern-based PII Detection Module
Uses regex patterns and contextual analysis
"""

import re
from typing import List
from presidio_analyzer import RecognizerResult
import pii_config as config


class PatternDetector:
    """Detect PII entities using pattern matching and contextual analysis"""
    
    def __init__(self):
        self.name_patterns = config.NAME_DETECTION_PATTERNS
        self.excluded_words = config.EXCLUDED_PERSON_KEYWORDS
        self.month_names = config.MONTH_NAMES
    
    def detect_contextual_names(self, text: str) -> List[RecognizerResult]:
        """
        Detect person names using contextual patterns (no hardcoded names)
        This is the smart pattern-based approach that works with ANY name
        """
        detected_names = []
        
        # Pattern 1: Names after introduction phrases ("I am", "My name is", etc.)
        for pattern in self.name_patterns["name_introduction"]:
            for match in re.finditer(pattern, text, re.IGNORECASE):
                name = match.group(1)
                if self._is_valid_name(name):
                    start = match.start(1)
                    end = match.end(1)
                    detected_names.append(RecognizerResult(
                        entity_type="PERSON",
                        start=start,
                        end=end,
                        score=0.90
                    ))
        
        # Pattern 2: Contextual names (e.g., "But sharan is", "Contact Dr. Name")
        for pattern in self.name_patterns["contextual_names"]:
            for match in re.finditer(pattern, text, re.IGNORECASE):
                name = match.group(1)
                if self._is_valid_name(name):
                    start = match.start(1)
                    end = match.end(1)
                    detected_names.append(RecognizerResult(
                        entity_type="PERSON",
                        start=start,
                        end=end,
                        score=0.85
                    ))
        
        # Pattern 3: Capitalized word pairs (e.g., "Priya Singh")
        pattern = self.name_patterns["capitalized_pairs"]
        for match in re.finditer(pattern, text):
            full_name = match.group(0)
            if self._is_valid_name(full_name):
                start = match.start()
                end = match.end()
                detected_names.append(RecognizerResult(
                    entity_type="PERSON",
                    start=start,
                    end=end,
                    score=0.80
                ))
        
        # Pattern 4: Full names with initials (e.g., "Dr. A P J Abdul Kalam")
        pattern = self.name_patterns["full_names_with_initials"]
        for match in re.finditer(pattern, text):
            full_name = match.group(1)
            if self._is_valid_name(full_name):
                start = match.start(1)
                end = match.end(1)
                detected_names.append(RecognizerResult(
                    entity_type="PERSON",
                    start=start,
                    end=end,
                    score=0.90
                ))
        
        return detected_names
    
    def _is_valid_name(self, name: str) -> bool:
        """
        Validate if a detected string is actually a person name
        Filters out false positives
        """
        name_lower = name.lower().strip()
        
        # Skip if it's in excluded keywords
        if name_lower in self.excluded_words:
            return False
        
        # Skip if it's a month name
        if name_lower in self.month_names:
            return False
        
        # Skip very short names (likely false positives)
        if len(name.strip()) < 2:
            return False
        
        # Skip if it's all uppercase (likely an acronym, not a name)
        if name.isupper() and len(name) < 4:
            return False
        
        return True
    
    def merge_overlapping_entities(self, entities: List[RecognizerResult]) -> List[RecognizerResult]:
        """
        Merge overlapping entities, keeping the one with higher confidence
        """
        if not entities:
            return []
        
        # Sort by start position
        sorted_entities = sorted(entities, key=lambda e: (e.start, -e.score))
        merged = []
        
        for entity in sorted_entities:
            # Check if it overlaps with any existing merged entity
            overlaps = False
            for i, existing in enumerate(merged):
                if self._entities_overlap(entity, existing):
                    overlaps = True
                    # Keep the one with higher score
                    if entity.score > existing.score:
                        merged[i] = entity
                    break
            
            if not overlaps:
                merged.append(entity)
        
        return merged
    
    def _entities_overlap(self, e1: RecognizerResult, e2: RecognizerResult) -> bool:
        """Check if two entities overlap"""
        return not (e1.end <= e2.start or e2.end <= e1.start)
