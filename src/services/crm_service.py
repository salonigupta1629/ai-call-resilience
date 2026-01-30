"""
Mock CRM service for customer data.
"""

import asyncio
import random
from typing import Optional, Dict

# Fixed imports
from src.core.exceptions import (
    ServiceUnavailableError, ServiceTimeoutError,
    AuthenticationError
)
from src.core.circuit_breaker import CircuitBreaker
from src.core.retry import RetryManager


class CRMService:
    """Mock CRM service for customer data"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        
        # Initialize resilience components
        self.circuit_breaker = CircuitBreaker(
            name="CRM_Service",
            failure_threshold=2,
            reset_timeout=30
        )
        
        self.retry_manager = RetryManager(
            max_attempts=2,
            initial_delay=1,
            backoff_factor=2.0
        )
        
        self.health_status = True
        
        # Mock customer database
        self.customers = {
            "+1234567890": {"name": "John Doe", "email": "john@example.com", "plan": "premium"},
            "+0987654321": {"name": "Jane Smith", "email": "jane@example.com", "plan": "basic"},
            "+1112223333": {"name": "Bob Johnson", "email": "bob@example.com", "plan": "premium"},
            "+4445556666": {"name": "Alice Brown", "email": "alice@example.com", "plan": "enterprise"},
        }
    
    async def get_customer_info(self, phone: str) -> Optional[Dict]:
        """Get customer information by phone number"""
        
        if not self.circuit_breaker.can_execute():
            raise ServiceUnavailableError("Circuit breaker is OPEN for CRM service")
        
        async def _call_api():
            await asyncio.sleep(random.uniform(0.1, 0.3))
            
            rand = random.random()
            
            if rand < 0.1:  # 10% service unavailable
                raise ServiceUnavailableError("CRM service unavailable")
            elif rand < 0.12:  # 2% timeout
                raise ServiceTimeoutError("CRM request timeout")
            elif rand < 0.13:  # 1% auth error
                raise AuthenticationError("Invalid CRM API key")
            
            # Success - return customer data or None if not found
            return self.customers.get(phone)
        
        try:
            result = await self.retry_manager.execute_with_retry(_call_api)
            self.circuit_breaker.record_success()
            return result
            
        except ServiceUnavailableError as e:
            self.circuit_breaker.record_failure()
            raise e
    
    async def health_check(self) -> bool:
        """Health check for CRM service"""
        await asyncio.sleep(0.05)
        self.health_status = random.random() > 0.05  # 95% healthy
        return self.health_status
