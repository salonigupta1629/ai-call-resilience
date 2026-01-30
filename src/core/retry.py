"""
Retry logic with exponential backoff.
Only retries transient errors, not permanent ones.
"""

import asyncio
import time
from typing import Callable, Any, Optional
from .exceptions import TransientError, PermanentError

class RetryManager:
    """
    Manages retry logic with exponential backoff.
    
    Attributes:
        max_attempts: Maximum number of retry attempts
        initial_delay: Initial delay in seconds before first retry
        backoff_factor: Multiplier for exponential backoff
        max_delay: Maximum delay between retries
    """
    
    def __init__(
        self,
        max_attempts: int = 3,
        initial_delay: float = 5.0,
        backoff_factor: float = 2.0,
        max_delay: float = 60.0
    ):
        self.max_attempts = max_attempts
        self.initial_delay = initial_delay
        self.backoff_factor = backoff_factor
        self.max_delay = max_delay
        
    async def execute_with_retry(
        self,
        func: Callable,
        *args,
        **kwargs
    ) -> Any:
        """
        Execute a function with retry logic for transient errors.
        
        Args:
            func: Async function to execute
            *args: Arguments to pass to the function
            **kwargs: Keyword arguments to pass to the function
            
        Returns:
            Result of the function execution
            
        Raises:
            PermanentError: If a permanent error occurs (no retry)
            TransientError: If all retry attempts fail
        """
        last_exception: Optional[Exception] = None
        
        for attempt in range(1, self.max_attempts + 1):
            try:
                result = await func(*args, **kwargs)
                
                if attempt > 1:
                    print(f"✓ Attempt {attempt} succeeded after {attempt-1} retries")
                
                return result
                
            except PermanentError as e:
                print(f"✗ Permanent error on attempt {attempt}: {e}")
                raise e
                
            except TransientError as e:
                last_exception = e
                
                if attempt < self.max_attempts:
                    delay = min(
                        self.initial_delay * (self.backoff_factor ** (attempt - 1)),
                        self.max_delay
                    )
                    
                    print(f" Attempt {attempt} failed: {e}")
                    print(f"  ↳ Retrying in {delay:.1f} seconds...")
                    
                    # Wait before retry
                    await asyncio.sleep(delay)
                else:
                    # All attempts failed
                    print(f"✗ All {self.max_attempts} attempts failed")
                    raise last_exception
        
        # This should never be reached, but just in case
        if last_exception:
            raise last_exception
        else:
            raise RuntimeError("Unexpected error in retry logic")
