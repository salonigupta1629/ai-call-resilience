"""
Circuit Breaker pattern implementation.
Prevents cascading failures by failing fast when a service is unhealthy.
"""

import time
from enum import Enum
from typing import Optional, Dict, Any


class CircuitState(Enum):
    CLOSED = "CLOSED"      
    OPEN = "OPEN"         
    HALF_OPEN = "HALF_OPEN"  


class CircuitBreaker:
    """
    Circuit breaker implementation with three states:
    - CLOSED: Normal operation
    - OPEN: Fail-fast, reject all requests
    - HALF_OPEN: Allow one test request to check recovery
    """
    
    def __init__(
        self,
        name: str,
        failure_threshold: int = 5,
        reset_timeout: float = 60.0,
        half_open_max_requests: int = 1
    ):
        self.name = name
        self.state = CircuitState.CLOSED
        self.failure_count = 0
        self.failure_threshold = failure_threshold
        self.reset_timeout = reset_timeout
        self.half_open_max_requests = half_open_max_requests
        self.half_open_request_count = 0
        self.last_failure_time: Optional[float] = None
        self.last_state_change = time.time()
        self.success_count = 0
        self.total_requests = 0
    
    def can_execute(self) -> bool:
        """Check if request can be sent through circuit breaker"""
        self.total_requests += 1
        
        if self.state == CircuitState.OPEN:
            if (self.last_failure_time and 
                time.time() - self.last_failure_time > self.reset_timeout):
                self.state = CircuitState.HALF_OPEN
                self.half_open_request_count = 0
                self.last_state_change = time.time()
                print(f"Circuit breaker {self.name} moved to HALF_OPEN state")
                return True
            return False
        
        elif self.state == CircuitState.HALF_OPEN:
            if self.half_open_request_count < self.half_open_max_requests:
                self.half_open_request_count += 1
                return True
            return False
        
        return True
    
    def record_success(self):
        """Record a successful request"""
        self.success_count += 1
        
        if self.state == CircuitState.HALF_OPEN:
            self.state = CircuitState.CLOSED
            self.failure_count = 0
            self.half_open_request_count = 0
            self.last_state_change = time.time()
            print(f"Circuit breaker {self.name} reset to CLOSED state")
        elif self.state == CircuitState.CLOSED:
            if self.failure_count > 0:
                self.failure_count = max(0, self.failure_count - 1)
    
    def record_failure(self):
        """Record a failed request"""
        self.failure_count += 1
        self.last_failure_time = time.time()
        
        if self.state == CircuitState.HALF_OPEN:
            self.state = CircuitState.OPEN
            self.last_state_change = time.time()
            print(f"Circuit breaker {self.name} returned to OPEN state")
        
        elif (self.state == CircuitState.CLOSED and 
              self.failure_count >= self.failure_threshold):
            self.state = CircuitState.OPEN
            self.last_state_change = time.time()
            print(f"Circuit breaker {self.name} OPENED due to {self.failure_count} failures")
    
    def get_state(self) -> str:
        return self.state.value
    
    def get_stats(self) -> Dict[str, Any]:
        """Get statistics about circuit breaker"""
        return {
            "name": self.name,
            "state": self.get_state(),
            "failure_count": self.failure_count,
            "failure_threshold": self.failure_threshold,
            "success_count": self.success_count,
            "total_requests": self.total_requests,
            "last_failure_time": self.last_failure_time,
            "reset_timeout": self.reset_timeout,
            "last_state_change": self.last_state_change,
            "uptime": time.time() - self.last_state_change
        }
    
    def is_open(self) -> bool:
        return self.state == CircuitState.OPEN
    
    def is_closed(self) -> bool:
        return self.state == CircuitState.CLOSED
    
    def is_half_open(self) -> bool:
        return self.state == CircuitState.HALF_OPEN
    
    def reset(self):
        """Manually reset the circuit breaker"""
        self.state = CircuitState.CLOSED
        self.failure_count = 0
        self.success_count = 0
        self.half_open_request_count = 0
        self.last_failure_time = None
        self.last_state_change = time.time()
        print(f"Circuit breaker {self.name} manually reset")
