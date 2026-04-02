"""
Behavior Analysis Module
Analyzes caller behavior patterns to generate a suspicious behavior score.
Tracks: repeated calls, unknown callers, and simulated call duration.
"""

import random
from collections import defaultdict
from datetime import datetime


class BehaviorAnalyzer:
    """
    Tracks call history per caller_id and scores suspicious behavior.
    Uses in-memory storage (can be swapped with a database).
    """

    def __init__(self):
        """Initialize call tracking dictionaries."""
        # Tracks how many times each caller_id has called
        self.call_count = defaultdict(int)

        # Tracks known/trusted callers (whitelist)
        # In a real system, this would be loaded from a database
        self.known_callers = {"+1800FAMILY", "+1800DOCTOR", "TRUSTED_001"}

        # Tracks call timestamps per caller
        self.call_history = defaultdict(list)

    def analyze(self, caller_id: str) -> float:
        """
        Analyze the behavior of a caller and return a suspicion score.

        Scoring factors:
        1. Repeated calls in a short window → higher score
        2. Unknown caller (not in whitelist) → adds score
        3. Simulated short call duration → adds score (scammers often hang up fast)

        Args:
            caller_id: The unique identifier or phone number of the caller

        Returns:
            behavior_score: Float between 0.0 (safe) and 1.0 (very suspicious)
        """
        score = 0.0

        # Record this call
        self.call_count[caller_id] += 1
        self.call_history[caller_id].append(datetime.now())

        # --- Factor 1: Repeated calls ---
        # More than 3 calls = suspicious, more than 6 = very suspicious
        count = self.call_count[caller_id]
        if count > 6:
            score += 0.5
        elif count > 3:
            score += 0.3
        elif count > 1:
            score += 0.1

        # --- Factor 2: Unknown caller ---
        # If the caller is not in the trusted list, add to score
        if caller_id not in self.known_callers:
            score += 0.3

        # --- Factor 3: Simulated call duration ---
        # In a real system, this would come from call metadata
        # Here we simulate: short calls (< 30s) are more suspicious
        simulated_duration_seconds = random.randint(10, 300)
        if simulated_duration_seconds < 30:
            score += 0.2
        elif simulated_duration_seconds < 60:
            score += 0.1

        # Clamp the score between 0.0 and 1.0
        score = min(score, 1.0)

        print(f"[BehaviorAnalyzer] caller_id={caller_id}, calls={count}, behavior_score={score:.2f}")
        return float(score)
