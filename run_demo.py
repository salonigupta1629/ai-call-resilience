#!/usr/bin/env python3
"""
Main demo script for AI Call Agent Resilience System.
This file should be run from the project root.
"""

import asyncio
import sys
import os

# Add the src directory to Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
src_dir = os.path.join(current_dir, 'src')
sys.path.insert(0, src_dir)

# Now import using relative imports
try:
    from core.exceptions import (
        ServiceUnavailableError, AuthenticationError,
        QuotaExceededError, PermanentError
    )
    from core.retry import RetryManager
    from core.circuit_breaker import CircuitBreaker
    from monitoring.logger import ResilienceLogger
    from monitoring.alerts import AlertManager, MockAlertChannel
    from monitoring.health_check import HealthCheckManager
    from services.elevenlabs import ElevenLabsService
    from services.llm_service import LLMService
    from services.crm_service import CRMService
    
    print("✅ All imports successful!")
    
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("Current Python path:", sys.path)
    sys.exit(1)


class AICallAgent:
    """
    Main AI Call Agent with complete resilience system.
    Implements all required features from the assignment.
    """
    
    def __init__(self):
        print("🤖 Initializing AI Call Agent with Resilience System...")
        
        # Initialize services with resilience components
        self.elevenlabs = ElevenLabsService(api_key="fake-elevenlabs-key", failure_rate=0.7)
        self.llm = LLMService(api_key="fake-llm-key")
        self.crm = CRMService(api_key="fake-crm-key")
        
        # Initialize monitoring
        self.logger = ResilienceLogger(
            log_file="error_logs.json"
        )
        
        self.alert_manager = AlertManager()
        # Add mock alert channel (replace with real channels in production)
        self.alert_manager.add_channel(MockAlertChannel("MockAlerts"))
        
        self.health_check_manager = HealthCheckManager(check_interval=10)  # 10 seconds for demo
        
        # Register services for health checks
        self.health_check_manager.register_service("ElevenLabs", self.elevenlabs.health_check)
        self.health_check_manager.register_service("LLM", self.llm.health_check)
        self.health_check_manager.register_service("CRM", self.crm.health_check)
        
        # Call queue simulation
        self.call_queue = [
            {"id": 1, "contact": "John Doe", "phone": "+1234567890", "message": "Hello John"},
            {"id": 2, "contact": "Jane Smith", "phone": "+0987654321", "message": "Hello Jane"},
            {"id": 3, "contact": "Bob Johnson", "phone": "+1112223333", "message": "Hello Bob"},
            {"id": 4, "contact": "Alice Brown", "phone": "+4445556666", "message": "Hello Alice"},
        ]
        
        self.processed_calls = []
        self.failed_calls = []
        
        print("✅ AI Call Agent initialized successfully")
    
    async def process_call(self, call: Dict) -> bool:
        """
        Process a single call with complete resilience:
        1. Check circuit breakers
        2. Retry on transient errors
        3. Log errors
        4. Send alerts for critical failures
        5. Graceful degradation
        """
        print(f"\n📞 Processing call to {call['contact']} ({call['phone']})")
        
        try:
            # Step 1: Get customer info from CRM (with resilience)
            customer_info = await self.crm.get_customer_info(call["phone"])
            
            if not customer_info:
                print(f"   ⚠️ Customer not found in CRM")
                # Use fallback - continue with minimal info
                customer_info = {"name": call["contact"], "plan": "unknown"}
            
            # Step 2: Generate conversation using LLM
            conversation = await self.llm.generate_conversation(
                f"Customer: {customer_info['name']}, Plan: {customer_info.get('plan', 'unknown')}",
                call["message"]
            )
            
            # Step 3: Generate speech using ElevenLabs (THIS IS THE REQUIRED SCENARIO)
            audio = await self.elevenlabs.generate_speech(conversation)
            
            # Step 4: Simulate making the call
            print(f"   🔊 Playing: {audio[:50]}...")
            await asyncio.sleep(1)  # Simulate call duration
            
            # Log success
            self.logger.log_event(
                "CALL_SUCCESS",
                f"Call to {call['contact']} completed successfully",
                service_name="AICallAgent",
                context={"call_id": call["id"], "contact": call["contact"]}
            )
            
            self.processed_calls.append(call)
            print(f"   ✅ Call completed successfully")
            return True
            
        except ServiceUnavailableError as e:
            # Handle ElevenLabs 503 scenario (REQUIRED)
            self.logger.log_error(
                service_name="ElevenLabs",
                error_category="TRANSIENT",
                error_message=str(e),
                retry_count=3,  # After retries fail
                circuit_breaker_state=self.elevenlabs.circuit_breaker.get_state(),
                context={
                    "call_id": call["id"],
                    "contact": call["contact"],
                    "phone": call["phone"]
                }
            )
            
            # Send alert if circuit breaker opened
            if self.elevenlabs.circuit_breaker.is_open():
                self.alert_manager.send_alert(
                    alert_type="CIRCUIT_BREAKER_OPEN",
                    message=f"ElevenLabs circuit breaker OPENED. Service unavailable: {str(e)}",
                    severity="HIGH",
                    metadata={
                        "service": "ElevenLabs",
                        "failure_count": self.elevenlabs.circuit_breaker.failure_count,
                        "call_id": call["id"]
                    }
                )
            
            # Mark call as failed
            self.failed_calls.append(call)
            print(f"   ❌ Call failed: {str(e)}")
            print(f"   ⚡ Circuit breaker state: {self.elevenlabs.circuit_breaker.get_state()}")
            print(f"   ⏭  Moving to next contact in queue...")
            return False
            
        except (QuotaExceededError, AuthenticationError) as e:
            # Handle permanent errors
            self.logger.log_error(
                service_name="AICallAgent",
                error_category="PERMANENT",
                error_message=str(e),
                retry_count=0,
                circuit_breaker_state="N/A",
                context={"call_id": call["id"]}
            )
            
            self.alert_manager.send_alert(
                alert_type="PERMANENT_FAILURE",
                message=f"Call failed permanently: {str(e)}",
                severity="CRITICAL",
                metadata={"call_id": call["id"], "error_type": type(e).__name__}
            )
            
            self.failed_calls.append(call)
            print(f"   ❌ Permanent failure: {str(e)}")
            return False
            
        except Exception as e:
            # Handle any other errors
            self.logger.log_error(
                service_name="AICallAgent",
                error_category="UNKNOWN",
                error_message=str(e),
                retry_count=0,
                circuit_breaker_state="N/A",
                context={"call_id": call["id"]}
            )
            
            self.failed_calls.append(call)
            print(f"   ❌ Unexpected error: {str(e)}")
            return False
    
    async def run(self):
        """Main execution loop"""
        print("\n" + "="*60)
        print("🚀 Starting AI Call Agent with Complete Resilience System")
        print("="*60)
        
        # Log system start
        self.logger.log_event(
            "SYSTEM_START",
            "AI Call Agent starting with complete resilience system",
            service_name="AICallAgent"
        )
        
        # Start health checks
        self.health_check_manager.start()
        
        # Process call queue
        print(f"\n📋 Processing {len(self.call_queue)} calls in queue...")
        
        for call in self.call_queue:
            success = await self.process_call(call)
            
            if not success:
                # Graceful degradation: skip failed call, continue with next
                continue
            
            # Small delay between calls
            await asyncio.sleep(2)
        
        # Stop health checks
        self.health_check_manager.stop()
        
        # Show summary
        self._show_summary()
    
    def _show_summary(self):
        """Show processing summary"""
        print("\n" + "="*60)
        print("📊 Processing Complete")
        print("="*60)
        
        print(f"\n📈 Statistics:")
        print(f"   Total calls: {len(self.call_queue)}")
        print(f"   Successful: {len(self.processed_calls)}")
        print(f"   Failed: {len(self.failed_calls)}")
        print(f"   Success rate: {len(self.processed_calls)/len(self.call_queue)*100:.1f}%")
        
        print(f"\n🔧 Service Status:")
        health_status = self.health_check_manager.get_all_health_status()
        for service, status in health_status.items():
            status_emoji = "✅" if status["healthy"] else "❌"
            print(f"   {status_emoji} {service}: {'Healthy' if status['healthy'] else 'Unhealthy'}")
        
        print(f"\n📝 Logs saved to: error_logs.json")
        
        # Show recent logs
        recent_logs = self.logger.get_recent_logs(5)
        if recent_logs:
            print(f"\n📋 Recent logs:")
            for log in recent_logs:
                level_emoji = "🔴" if log["level"] == "ERROR" else "🟡" if log["level"] == "WARNING" else "🔵"
                print(f"  {level_emoji} [{log['timestamp']}] {log['service']}: {log['error_message'][:60]}...")
        
        # Show recent alerts
        recent_alerts = self.alert_manager.get_recent_alerts(3)
        if recent_alerts:
            print(f"\n🚨 Recent alerts:")
            for alert in recent_alerts:
                severity_emoji = "🔴" if alert["severity"] == "CRITICAL" else "🟡" if alert["severity"] == "HIGH" else "🔵"
                print(f"  {severity_emoji} [{alert['timestamp']}] {alert['alert_type']}: {alert['message'][:60]}...")


async def main():
    """Main entry point"""
    try:
        agent = AICallAgent()
        await agent.run()
    except KeyboardInterrupt:
        print("\n\n🛑 AI Call Agent stopped by user")
    except Exception as e:
        print(f"\n❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
