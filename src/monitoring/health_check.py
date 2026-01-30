"""
Health check system for monitoring external services.
Runs periodic checks and updates service health state.
"""

import asyncio
import time
from typing import Dict, List, Optional
from datetime import datetime


class HealthCheckManager:
    """
    Manages periodic health checks for external services.
    """
    
    def __init__(self, check_interval: int = 60):  
        self.check_interval = check_interval
        self.services = {}
        self.health_status = {}
        self.downtime_start = {}
        self.is_running = False
        self.task: Optional[asyncio.Task] = None
    
    def register_service(self, name: str, health_check_func):
        """Register a service for health checking"""
        self.services[name] = health_check_func
        self.health_status[name] = {
            "healthy": True,
            "last_checked": None,
            "last_change": datetime.now().isoformat(),
            "uptime": 0,
            "downtime": 0
        }
        print(f" Registered service for health checks: {name}")
    
    async def check_service(self, name: str):
        """Check health of a single service"""
        if name not in self.services:
            return False
        
        try:
            is_healthy = await self.services[name]()
            last_status = self.health_status[name]["healthy"]
            
            self.health_status[name]["healthy"] = is_healthy
            self.health_status[name]["last_checked"] = datetime.now().isoformat()
            
            if not is_healthy and last_status:
                self.downtime_start[name] = time.time()
                self.health_status[name]["last_change"] = datetime.now().isoformat()
                print(f" Service {name} is DOWN")
            
            elif is_healthy and not last_status:
                if name in self.downtime_start:
                    downtime = time.time() - self.downtime_start[name]
                    self.health_status[name]["downtime"] += downtime
                    del self.downtime_start[name]
                
                self.health_status[name]["last_change"] = datetime.now().isoformat()
                self.health_status[name]["uptime"] += self.check_interval
                print(f" Service {name} recovered")
            
            elif is_healthy:
                self.health_status[name]["uptime"] += self.check_interval
            
            else:
                if name in self.downtime_start:
                    downtime = time.time() - self.downtime_start[name]
                    self.health_status[name]["downtime"] = downtime
            
            return is_healthy
        
        except Exception as e:
            print(f" Health check failed for {name}: {e}")
            self.health_status[name]["healthy"] = False
            self.health_status[name]["last_checked"] = datetime.now().isoformat()
            return False
    
    async def run_health_checks(self):
        """Run health checks for all registered services"""
        print(f"🩺 Running health checks for {len(self.services)} services...")
        
        tasks = []
        for service_name in self.services:
            tasks.append(self.check_service(service_name))
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        healthy_count = sum(1 for r in results if r is True)
        print(f"   {healthy_count}/{len(self.services)} services healthy")
        
        return self.health_status
    
    async def _periodic_checker(self):
        """Background task for periodic health checks"""
        print(f" Starting periodic health checks every {self.check_interval} seconds")
        
        while self.is_running:
            try:
                await self.run_health_checks()
                await asyncio.sleep(self.check_interval)
            except asyncio.CancelledError:
                break
            except Exception as e:
                print(f" Error in health check loop: {e}")
                await asyncio.sleep(self.check_interval)
    
    def start(self):
        """Start periodic health checks"""
        if not self.is_running:
            self.is_running = True
            self.task = asyncio.create_task(self._periodic_checker())
            print(" Health check manager started")
    
    def stop(self):
        """Stop periodic health checks"""
        if self.is_running and self.task:
            self.is_running = False
            self.task.cancel()
            print(" Health check manager stopped")
    
    def get_service_health(self, name: str) -> Optional[Dict]:
        """Get health status of a specific service"""
        return self.health_status.get(name)
    
    def get_all_health_status(self) -> Dict:
        """Get health status of all services"""
        return self.health_status
    
    def is_service_healthy(self, name: str) -> bool:
        """Check if a service is healthy"""
        status = self.get_service_health(name)
        return status["healthy"] if status else False
