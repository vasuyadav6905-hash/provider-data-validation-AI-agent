"""
Provider Validation Module
Validates provider data against NPI registry and computes confidence scores
"""

import pandas as pd
from typing import Dict, List, Tuple
from npi_check import lookup_provider


def calculate_confidence_score(match_result: Dict, name: str, specialty: str, address: str) -> Tuple[float, str]:
    """
    Calculate confidence score and status for a provider
    Returns: (confidence_score, status)
    Status: 'Verified', 'Review', 'Invalid'
    """
    if match_result is None:
        return 0.0, "Invalid"
    
    match_score = match_result.get("match_score", 0.0)
    name_sim = match_result.get("name_similarity", 0.0)
    addr_sim = match_result.get("address_similarity", 0.0)
    
    # Base confidence from match score
    confidence = match_score * 100
    
    # Determine status based on confidence
    if confidence >= 90:
        status = "Verified"
    elif confidence >= 70:
        status = "Review"
    else:
        status = "Invalid"
    
    # Adjust confidence if name or address similarity is low
    if name_sim < 0.8:
        confidence *= 0.9
    if addr_sim < 0.7:
        confidence *= 0.85
    
    return round(confidence, 2), status


def validate_providers(df: pd.DataFrame) -> pd.DataFrame:
    """
    Validate all providers in the dataframe
    Returns dataframe with validation results
    """
    results = []
    
    for idx, row in df.iterrows():
        name = str(row.get("Name", "")).strip()
        specialty = str(row.get("Specialty", "")).strip()
        address = str(row.get("Address", "")).strip()
        
        # Lookup provider in NPI registry
        match_result = lookup_provider(name, specialty, address)
        
        # Calculate confidence score and status
        confidence, status = calculate_confidence_score(match_result, name, specialty, address)
        
        # Prepare result
        result = {
            "Name": name,
            "Specialty": specialty,
            "Address": address,
            "NPI": match_result.get("npi", "N/A") if match_result else "N/A",
            "Confidence Score": confidence,
            "Status": status,
            "Match Score": match_result.get("match_score", 0.0) if match_result else 0.0
        }
        
        results.append(result)
    
    return pd.DataFrame(results)


def get_validation_summary(df: pd.DataFrame) -> Dict:
    """Get summary statistics of validation results"""
    total = len(df)
    verified = len(df[df["Status"] == "Verified"])
    review = len(df[df["Status"] == "Review"])
    invalid = len(df[df["Status"] == "Invalid"])
    avg_confidence = df["Confidence Score"].mean()
    
    return {
        "total": total,
        "verified": verified,
        "review": review,
        "invalid": invalid,
        "avg_confidence": round(avg_confidence, 2)
    }

