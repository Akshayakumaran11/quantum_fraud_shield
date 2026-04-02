"""
Risk Scoring System & Decision Engine
Combines voice and behavior scores into a final risk score,
classifies the risk level, and makes a decision.
"""


def calculate_risk_score(voice_score: float, behavior_score: float) -> float:
    """
    Combine voice and behavior scores into a single final risk score.

    Formula:
        final_risk = (voice_score * 0.6) + (behavior_score * 0.4)

    Voice score gets higher weight because it directly detects AI/deepfake audio.
    Behavior score adds context (e.g., repeated unknown callers).

    Args:
        voice_score: ML model's scam probability (0.0 to 1.0)
        behavior_score: Behavior suspicion score (0.0 to 1.0)

    Returns:
        final_risk: Combined risk score (0.0 to 1.0)
    """
    final_risk = (voice_score * 0.6) + (behavior_score * 0.4)

    # Clamp to valid range just in case
    final_risk = max(0.0, min(1.0, final_risk))

    print(f"[RiskScorer] voice={voice_score:.3f}, behavior={behavior_score:.3f}, final={final_risk:.3f}")
    return final_risk


def classify_risk(risk_score: float) -> str:
    """
    Classify a risk score into a named risk level.

    Thresholds:
        - LOW:    score < 0.4  → Likely safe
        - MEDIUM: 0.4 ≤ score < 0.7  → Suspicious
        - HIGH:   score ≥ 0.7  → Likely scam

    Args:
        risk_score: Final combined risk score (0.0 to 1.0)

    Returns:
        Risk level string: "LOW", "MEDIUM", or "HIGH"
    """
    if risk_score >= 0.7:
        return "HIGH"
    elif risk_score >= 0.4:
        return "MEDIUM"
    else:
        return "LOW"


def make_decision(risk_level: str) -> str:
    """
    Make a call handling decision based on the risk level.

    Decision rules:
        - LOW    → ALLOW  (pass through to the elderly user)
        - MEDIUM → WARN   (alert the user but allow with caution)
        - HIGH   → BLOCK  (block the call completely)

    Args:
        risk_level: "LOW", "MEDIUM", or "HIGH"

    Returns:
        Decision string: "ALLOW", "WARN", or "BLOCK"
    """
    decisions = {
        "LOW": "ALLOW",
        "MEDIUM": "WARN",
        "HIGH": "BLOCK"
    }
    decision = decisions.get(risk_level, "BLOCK")  # Default to BLOCK if unknown
    print(f"[DecisionEngine] risk_level={risk_level} → decision={decision}")
    return decision
