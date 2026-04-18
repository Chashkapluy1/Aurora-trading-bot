import asyncio
import functools
from typing import Callable, Any, TypeVar, Awaitable, Optional, Union

from utils.stability import setup_logger

logger, error_logger = setup_logger()

T = TypeVar("T")

async def retry_async(
    func: Callable[..., Awaitable[T]],
    *args: Any,
    max_attempts: int = 3,
    delay: float = 0.3,
    **kwargs: Any
) -> T:
    """
    Executes an asynchronous function with automatic retries.

    Args:
        func: The async function to execute.
        max_attempts: Maximum number of attempts.
        delay: Delay between attempts in seconds.
        *args: Positional arguments for func.
        **kwargs: Keyword arguments for func.

    Returns:
        The result of the function call.

    Raises:
        The exception from the last attempt if all fail.
        asyncio.CancelledError: If the task is cancelled.
    """
    last_err: Optional[Exception] = None
    
    for attempt in range(1, max_attempts + 1):
        try:
            return await func(*args, **kwargs)
        except asyncio.CancelledError:
            raise
        except Exception as e:
            last_err = e
            logger.warning(
                f"RetryAsync {attempt}/{max_attempts} for {func.__name__}: {e}"
            )
            if attempt < max_attempts:
                await asyncio.sleep(delay)
    
    error_logger.error(
        f"FAILED RetryAsync {func.__name__} after {max_attempts} attempts. "
        f"Last error: {last_err}",
        exc_info=last_err if last_err else None
    )
    if last_err:
        raise last_err
    raise RuntimeError("Unknown error in retry_async")


async def safe_async(
    func: Callable[..., Awaitable[T]],
    *args: Any,
    **kwargs: Any
) -> Optional[T]:
    """
    Executes an async function safely, returning None on error.
    Logs the full traceback for debugging.
    """
    try:
        return await func(*args, **kwargs)
    except asyncio.CancelledError:
        raise
    except Exception as e:
        error_logger.error(
            f"SafeAsync error in {func.__name__}: {e}", 
            exc_info=True
        )
        return None


# --- Decorators ---

def async_retry(max_attempts: int = 3, delay: float = 0.3) -> Callable:
    """Decorator for retry_async."""
    def decorator(func: Callable[..., Awaitable[T]]) -> Callable[..., Awaitable[T]]:
        @functools.wraps(func)
        async def wrapper(*args: Any, **kwargs: Any) -> T:
            return await retry_async(
                func, 
                *args, 
                max_attempts=max_attempts, 
                delay=delay, 
                **kwargs
            )
        return wrapper
    return decorator
