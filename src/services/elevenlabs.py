"""
Mock ElevenLabs service with realistic error simulation.
Implements the required ElevenLabs 503 scenario.
"""

import asyncio
import random
from typing import Optional

# Fixed imports - use absolute path
from src.core.exceptions import (
    ServiceUnavailableError, ServiceTimeoutError,
    QuotaExceededError, AuthenticationError
)
from src.core.circuit_breaker import CircuitBreaker
from src.core.retry import RetryManager


class ElevenLabsService:
    """Mock ElevenLabs service with configurable failure modes"""
    
    def __init__(
        self,
        api_key: str,
        failure_rate: float = 0.3,  # 30% failure rate
        timeout_rate: float = 0.1,   # 10% timeout rate
        quota_exceeded_rate: float = 0.05  # 5% quota exceeded
    ):
        self.api_key = api_key
        self.failure_rate = failure_rate
        self.timeout_rate = timeout_rate
        self.quota_exceeded_rate = quota_exceeded_rate
        
        # Initialize resilience components
        self.circuit_breaker = CircuitBreaker(
            name="ElevenLabs",
            failure_threshold=3,
            reset_timeout=30
        )
        
        self.retry_manager = RetryManager(
            max_attempts=3,
            initial_delay=5,  # Starting at 5 seconds as required
            backoff_factor=2.0
        )
        
        self.health_status = True
        self.total_calls = 0
        self.failed_calls = 0
    
    async def generate_speech(self, text: str) -> Optional[str]:
        """
        Generate speech from text with simulated failures.
        Implements the required ElevenLabs 503 scenario.
        """
        self.total_calls += 1
        
        # Check circuit breaker first
        if not self.circuit_breaker.can_execute():
            raise ServiceUnavailableError("Circuit breaker is OPEN for ElevenLabs")
        
        async def _call_api():
            """Actual API call simulation"""
            # Simulate network delay
            await asyncio.sleep(random.uniform(0.1, 0.5))
            
            # Simulate random failures based on configured rates
            rand = random.random()
            
            if rand < self.failure_rate:
                # 503 Service Unavailable (transient error)
                raise ServiceUnavailableError("ElevenLabs service unavailable (503)")
            
            elif rand < self.failure_rate + self.timeout_rate:
                # Timeout error
                raise ServiceTimeoutError("Request to ElevenLabs timed out")
            
            elif rand < self.failure_rate + self.timeout_rate + self.quota_exceeded_rate:
                # Quota exceeded (permanent error)
                raise QuotaExceededError("ElevenLabs API quota exceeded")
            
            elif random.random() < 0.01:  # 1% chance of auth error
                # Authentication error (permanent)
                raise AuthenticationError("Invalid ElevenLabs API key")
            
            # Success case
            return f"🎙️ Audio generated: '{text[:50]}...' (ElevenLabs)"
        
        try:
            # Use retry manager (only retries transient errors)
            result = await self.retry_manager.execute_with_retry(_call_api)
            
            # Record success in circuit breaker
            self.circuit_breaker.record_success()
            return result
            
        except ServiceUnavailableError as e:
            # This is the key scenario from requirements
            self.failed_calls += 1
            self.circuit_breaker.record_failure()
            
            # Log circuit breaker opening
            if self.circuit_breaker.is_open():
                print(f"🚨 ElevenLabs circuit breaker OPENED after {self.circuit_breaker.failure_count} failures")
            
            raise e
            
        except (QuotaExceededError, AuthenticationError) as e:
            # Permanent errors - don't retry, but record failure
            self.failed_calls += 1
            self.circuit_breaker.record_failure()
            raise e
    
    async def health_check(self) -> bool:
        """Health check for ElevenLabs service"""
        try:
            # Simulate health check API call
            await asyncio.sleep(0.1)
            
            # Randomly fail health check (10% chance)
            self.health_status = random.random() > 0.1
            return self.health_status
            
        except Exception:
            self.health_status = False
            return False
    
    def get_stats(self):
        """Get service statistics"""
        return {
            "total_calls": self.total_calls,
            "failed_calls": self.failed_calls,
            "success_rate": (self.total_calls - self.failed_calls) / self.total_calls if self.total_calls > 0 else 1.0,
            "circuit_breaker_state": self.circuit_breaker.get_state(),
            "health_status": self.health_status
        }
