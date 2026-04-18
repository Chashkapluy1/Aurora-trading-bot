"""
TFAS: Total Fusion Analysis System.
Aggregates scores from different analytical engines.
"""

from config.loader import x_config

class TFAS:
    """
    Total Fusion Analysis System.
    Calculates weighted final score for trading signals.
    """
    @staticmethod
    def calculate_final_score(
        impulse: float,
        breakout: float,
        reversal: float,
        trend: float
    ) -> float:
        """
        Calculates final score based on weights from config.
        
        Args:
            impulse: Score 0.0-1.0 from Impulse Engine.
            breakout: Score 0.0-1.0 from Breakout Engine.
            reversal: Score 0.0-1.0 from Reversal Engine.
            trend: Score 0.0-1.0 from Trend Engine.
            
        Returns:
            float: Weighted score between 0.0 and 1.0.
        """
        weights = x_config.weights
        
        w_imp = weights.get("IMPULSE", 0.32)
        w_brk = weights.get("BREAKOUT", 0.28)
        w_rev = weights.get("REVERSAL", 0.18)
        w_trd = weights.get("TREND", 0.22)
        
        final = (
            impulse * w_imp +
            breakout * w_brk +
            reversal * w_rev +
            trend * w_trd
        )
        
        return min(1.0, max(0.0, final))
