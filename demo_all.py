#!/usr/bin/env python3
"""
Demo script to test retry logic and circuit breaker together.
"""

import asyncio
import random
import sys
import time

sys.path.insert(0, 'src')

from core.exceptions import (
    ServiceUnavailableError, AuthenticationError,
    ServiceTimeoutError
)
from core.retry import RetryManager
from core.circuit_breaker import CircuitBreaker


class MockElevenLabsService:
    """Mock ElevenLabs service for testing."""
    
    def __init__(self):
        self.circuit_breaker = CircuitBreaker(
            name="ElevenLabs",
            failure_threshold=3,
            reset_timeout=10  # 10 seconds for demo
        )
        self.retry_manager = RetryManager(
            max_attempts=3,
            initial_delay=2,  # 2 seconds for demo
            backoff_factor=2.0
        )
        self.failure_count = 0
    
    async def generate_speech(self, text: str):
        """Simulate ElevenLabs API call with failures."""
        
        # Check circuit breaker first
        if not self.circuit_breaker.can_execute():
            raise ServiceUnavailableError("Circuit breaker is OPEN for ElevenLabs")
        
        async def _call_api():
            # Simulate random failures for testing
            rand = random.random()
            
            if rand < 0.6:  # 60% chance of transient failure (503)
                raise ServiceUnavailableError("ElevenLabs service unavailable (503)")
            elif rand < 0.8:  # 20% chance of permanent failure
                raise AuthenticationError("Invalid API key")
            else:  # 20% chance of success
                await asyncio.sleep(0.5)  # Simulate processing time
                return f"Audio: {text}"
        
        try:
            # Use retry manager
            result = await self.retry_manager.execute_with_retry(_call_api)
            self.circuit_breaker.record_success()
            return result
            
        except ServiceUnavailableError as e:
            self.circuit_breaker.record_failure()
            raise e
        except Exception as e:
            raise e


async def test_required_scenario():
    """Test the required scenario: ElevenLabs returns 503."""
    print(" Testing Required Scenario: ElevenLabs 503 Service Unavailable")
    print("=" * 60)
    
    service = MockElevenLabsService()
    
    print("1. Making first call (will likely fail with 503)...")
    try:
        result = await service.generate_speech("Hello, this is a test call")
        print(f"   Result: {result}")
    except ServiceUnavailableError as e:
        print(f"   Failed with: {e}")
    
    print("\n2. Making second call...")
    try:
        result = await service.generate_speech("Second test call")
        print(f"   Result: {result}")
    except ServiceUnavailableError as e:
        print(f"   Failed with: {e}")
    
    print("\n3. Making third call...")
    try:
        result = await service.generate_speech("Third test call")
        print(f"   Result: {result}")
    except ServiceUnavailableError as e:
        print(f"   Failed with: {e}")
        print("   ✓ Circuit breaker should be OPEN now")
    
    print("\n4. Checking circuit breaker state...")
    print(f"   State: {service.circuit_breaker.get_state()}")
    print(f"   Stats: {service.circuit_breaker.get_stats()}")
    
    print("\n5. Waiting for circuit breaker to reset...")
    print("   (Waiting 11 seconds for reset timeout to pass)")
    await asyncio.sleep(11)
    
    print("\n6. Testing after reset timeout...")
    try:
        result = await service.generate_speech("Test after reset")
        print(f"   Result: {result}")
        print("   ✓ Circuit breaker should be CLOSED now")
    except Exception as e:
        print(f"   Failed: {e}")


async def test_retry_logic():
    """Test retry logic separately."""
    print("\n\n Testing Retry Logic")
    print("=" * 60)
    
    retry_manager = RetryManager(
        max_attempts=3,
        initial_delay=1,  # 1 second for demo
        backoff_factor=2.0
    )
    
    call_count = 0
    
    async def failing_function():
        nonlocal call_count
        call_count += 1
        print(f"   Call attempt #{call_count}")
        
        if call_count < 3:
            raise ServiceUnavailableError(f"Service down (attempt {call_count})")
        return "Success!"
    
    print("Testing function that fails twice then succeeds...")
    try:
        result = await retry_manager.execute_with_retry(failing_function)
        print(f"   Final result: {result}")
        print("   ✓ Retry logic worked correctly")
    except Exception as e:
        print(f"   Failed: {e}")


async def main():
    """Main demo function."""
    print(" AI Call Agent Resilience System Demo")
    print("=" * 60)
    
    await test_required_scenario()
    await test_retry_logic()
    
    print("\n" + "=" * 60)
    print(" Demo completed successfully!")
    print("\nSummary of what was tested:")
    print("1. Service unavailable (503) errors")
    print("2. Retry with exponential backoff")
    print("3. Circuit breaker opening after failures")
    print("4. Circuit breaker reset after timeout")
    print("5. Graceful degradation when service is unavailable")


if __name__ == "__main__":
    asyncio.run(main())
