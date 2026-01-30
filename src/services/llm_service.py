"""
Mock LLM service (like OpenAI) with error simulation.
"""

import asyncio
import random
from typing import Optional

# Fixed imports
from src.core.exceptions import (
    ServiceUnavailableError, ServiceTimeoutError,
    QuotaExceededError, RateLimitError
)
from src.core.circuit_breaker import CircuitBreaker
from src.core.retry import RetryManager


class LLMService:
    """Mock LLM service for conversation generation"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        
        # Initialize resilience components
        self.circuit_breaker = CircuitBreaker(
            name="LLM_Service",
            failure_threshold=3,
            reset_timeout=45
        )
        
        self.retry_manager = RetryManager(
            max_attempts=2,
            initial_delay=2,
            backoff_factor=1.5
        )
        
        self.health_status = True
    
    async def generate_conversation(self, context: str, user_input: str) -> Optional[str]:
        """Generate conversation response"""
        
        if not self.circuit_breaker.can_execute():
            raise ServiceUnavailableError("Circuit breaker is OPEN for LLM service")
        
        async def _call_api():
            await asyncio.sleep(random.uniform(0.2, 1.0))
            
            rand = random.random()
            
            if rand < 0.2:  # 20% rate limit
                raise RateLimitError("LLM rate limit exceeded")
            elif rand < 0.25:  # 5% service unavailable
                raise ServiceUnavailableError("LLM service unavailable")
            elif rand < 0.27:  # 2% timeout
                raise ServiceTimeoutError("LLM request timeout")
            
            # Success
            return f"🤖 LLM Response to '{user_input[:30]}...': Based on context '{context[:50]}...'"
        
        try:
            result = await self.retry_manager.execute_with_retry(_call_api)
            self.circuit_breaker.record_success()
            return result
            
        except ServiceUnavailableError as e:
            self.circuit_breaker.record_failure()
            raise e
    
    async def health_check(self) -> bool:
        """Health check for LLM service"""
        await asyncio.sleep(0.05)
        self.health_status = random.random() > 0.15  # 85% healthy
        return self.health_status
