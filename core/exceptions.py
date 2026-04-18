"""
Aurora-X Custom Exceptions.
"""

class AuroraError(Exception):
    """Base exception for Aurora-X bot."""
    pass

class TraderError(AuroraError):
    """Raised when an exchange operation (OKX) fails."""
    pass

class ExecutorError(AuroraError):
    """Raised when order execution fails."""
    pass

class StrategyError(AuroraError):
    """Raised when strategy logic encounters an error."""
    pass

class DataProviderError(AuroraError):
    """Raised when fetching market data fails."""
    pass

class PositionSizingError(AuroraError):
    """Raised when position size calculation fails."""
    pass

class DBError(AuroraError):
    """Raised when database operations fail."""
    pass
