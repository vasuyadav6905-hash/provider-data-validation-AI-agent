"""
NPI Registry Lookup Module
Simulates NPI registry checking for provider validation
"""

import json
import os
from typing import Dict, Optional, List


def load_npi_registry() -> Dict:
    """Load the mock NPI registry from JSON file"""
    registry_path = os.path.join(os.path.dirname(__file__), 'mock_npi_registry.json')
    try:
        with open(registry_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return {"providers": []}


def normalize_string(text: str) -> str:
    """Normalize string for comparison (lowercase, remove extra spaces)"""
    if not text:
        return ""
    return " ".join(text.lower().strip().split())


def calculate_name_similarity(name1: str, name2: str) -> float:
    """Calculate similarity between two names (0-1 scale)"""
    name1_norm = normalize_string(name1)
    name2_norm = normalize_string(name2)
    
    if name1_norm == name2_norm:
        return 1.0
    
    # Check if names are similar (allowing for minor variations)
    if name1_norm in name2_norm or name2_norm in name1_norm:
        return 0.9
    
    # Simple word matching
    words1 = set(name1_norm.split())
    words2 = set(name2_norm.split())
    
    if not words1 or not words2:
        return 0.0
    
    common_words = words1.intersection(words2)
    total_words = words1.union(words2)
    
    return len(common_words) / len(total_words) if total_words else 0.0


def calculate_address_similarity(addr1: str, addr2: str) -> float:
    """Calculate similarity between two addresses (0-1 scale)"""
    addr1_norm = normalize_string(addr1)
    addr2_norm = normalize_string(addr2)
    
    if addr1_norm == addr2_norm:
        return 1.0
    
    # Check if addresses are similar
    if addr1_norm in addr2_norm or addr2_norm in addr1_norm:
        return 0.85
    
    # Simple word matching for addresses
    words1 = set(addr1_norm.split())
    words2 = set(addr2_norm.split())
    
    if not words1 or not words2:
        return 0.0
    
    common_words = words1.intersection(words2)
    total_words = words1.union(words2)
    
    return len(common_words) / len(total_words) if total_words else 0.0


def lookup_provider(name: str, specialty: str, address: str) -> Optional[Dict]:
    """
    Look up a provider in the NPI registry
    Returns matching provider info or None
    """
    registry = load_npi_registry()
    
    best_match = None
    best_score = 0.0
    
    name_norm = normalize_string(name)
    specialty_norm = normalize_string(specialty)
    address_norm = normalize_string(address)
    
    for provider in registry.get("providers", []):
        # Check specialty match first (must match)
        if normalize_string(provider.get("specialty", "")) != specialty_norm:
            continue
        
        # Calculate name similarity
        name_sim = calculate_name_similarity(name_norm, provider.get("name", ""))
        
        # Calculate address similarity
        addr_sim = calculate_address_similarity(address_norm, provider.get("address", ""))
        
        # Combined score (name and address both important)
        combined_score = (name_sim * 0.6) + (addr_sim * 0.4)
        
        if combined_score > best_score:
            best_score = combined_score
            best_match = {
                **provider,
                "match_score": combined_score,
                "name_similarity": name_sim,
                "address_similarity": addr_sim
            }
    
    # Only return if score is above threshold
    if best_match and best_score >= 0.7:
        return best_match
    
    return None

