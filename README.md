# AI Call Agent Resilience System

A robust error recovery and resilience system for an AI Call Agent that depends on multiple third-party services (ElevenLabs, LLM providers, CRM APIs).

##  Project Overview

This system implements comprehensive error handling patterns to ensure the AI Call Agent can:
- Detect and categorize failures
- Recover intelligently from transient errors
- Avoid cascading outages  
- Alert humans when needed
- Continue operating gracefully during partial failures

##  Features Implemented

###  1. Error Categorization
- **Transient errors**: Timeouts, 503 Service Unavailable, network failures
- **Permanent errors**: 401 Unauthorized, invalid payloads, quota exceeded
- Custom exception hierarchy with clear inheritance

###  2. Retry Logic with Exponential Backoff
- Configurable retry attempts (default: 3)
- Exponential backoff starting at 5 seconds (as required)
- Only retries transient errors
- Maximum delay limits

###  3. Circuit Breaker Pattern
- Three states: CLOSED, OPEN, HALF_OPEN
- Per-service circuit breakers
- Failure thresholds and reset timeouts
- Fail-fast behavior when service is unhealthy

###  4. Logging & Observability
- **Local file logging**: Structured JSON logs
- **Google Sheets integration**: For non-technical visibility (optional)
- Logs include: timestamp, service name, error category, retry count, circuit breaker state

###  5. Alert System
- **Email alerts**: SMTP-based notifications
- **Telegram alerts**: Bot notifications
- **Webhook alerts**: Generic HTTP endpoints
- **Mock alerts**: For testing without real credentials
- Triggers for: circuit breaker opening, permanent failures, extended downtime

###  6. Health Checks
- Periodic health checks for all services
- Automatic service health state updates
- Service recovery detection
- Background health monitoring

###  7. Graceful Degradation
- Skip failed calls, continue with next in queue
- Fallback behaviors for unavailable services
- Non-blocking error handling
- System continues operating during partial failures

##  Architecture Diagram

# AI Call Agent Resilience System

A robust error recovery and resilience system for an AI Call Agent that depends on multiple third-party services (ElevenLabs, LLM providers, CRM APIs).

##  Project Overview

This system implements comprehensive error handling patterns to ensure the AI Call Agent can:
- Detect and categorize failures
- Recover intelligently from transient errors
- Avoid cascading outages  
- Alert humans when needed
- Continue operating gracefully during partial failures

##  Features Implemented

###  1. Error Categorization
- **Transient errors**: Timeouts, 503 Service Unavailable, network failures
- **Permanent errors**: 401 Unauthorized, invalid payloads, quota exceeded
- Custom exception hierarchy with clear inheritance

###  2. Retry Logic with Exponential Backoff
- Configurable retry attempts (default: 3)
- Exponential backoff starting at 5 seconds (as required)
- Only retries transient errors
- Maximum delay limits

###  3. Circuit Breaker Pattern
- Three states: CLOSED, OPEN, HALF_OPEN
- Per-service circuit breakers
- Failure thresholds and reset timeouts
- Fail-fast behavior when service is unhealthy

###  4. Logging & Observability
- **Local file logging**: Structured JSON logs
- **Google Sheets integration**: For non-technical visibility (optional)
- Logs include: timestamp, service name, error category, retry count, circuit breaker state

###  5. Alert System
- **Email alerts**: SMTP-based notifications
- **Telegram alerts**: Bot notifications
- **Webhook alerts**: Generic HTTP endpoints
- **Mock alerts**: For testing without real credentials
- Triggers for: circuit breaker opening, permanent failures, extended downtime

###  6. Health Checks
- Periodic health checks for all services
- Automatic service health state updates
- Service recovery detection
- Background health monitoring

###  7. Graceful Degradation
- Skip failed calls, continue with next in queue
- Fallback behaviors for unavailable services
- Non-blocking error handling
- System continues operating during partial failures

##  Architecture Diagram
┌─────────────────────────────────────────────────────────────┐
│ AI Call Agent │
├─────────────────────────────────────────────────────────────┤
│ │
│ ┌─────────────┐ ┌─────────────┐ ┌─────────────────┐ │
│ │ Call │ │ Retry │ │ Circuit │ │
│ │ Queue │──│ with │──│ Breaker │ │
│ │ │ │ Exponential │ │ Pattern │ │
│ └─────────────┘ │ Backoff │ └─────────────────┘ │
│ └─────────────┘ │
│ │ │
│ ▼ │
│ ┌─────────────────────────┐ │
│ │ External Services: │ │
│ │ • ElevenLabs (503) │ │
│ │ • LLM Provider │ │
│ │ • CRM API │ │
│ └─────────────────────────┘ │
│ │ │
│ ▼ │
│ ┌─────────────────────────┐ │
│ │ Graceful Degradation │ │
│ │ • Skip failed calls │ │
│ │ • Continue with next │ │
│ └─────────────────────────┘ │
│ │ │
│ ▼ │
│ ┌─────────────────────────────────────────────────┐ │
│ │ Monitoring & Observability │ │
│ ├─────────────────────────────────────────────────┤ │
│ │ • Structured Logging (File + Google Sheets) │ │
│ │ • Alert System (Email/Telegram/Webhook) │ │
│ │ • Health Check Manager │ │
│ └─────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘


##  Setup & Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/salonigupta1629/ai-call-resilience.git
   cd ai-call-resilience

2. **Create virtual environment**
 python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

3. **Install dependencies**
pip install -r requirements.txt

4. **Configure the system**
Edit config/settings.yaml for your needs
For Google Sheets logging: Place credentials in credentials/
For real alerts: Update alert channels in configuration



```markdown
##  Proof of Execution

The `/proof/` directory contains screenshots demonstrating all required functionality:

###  system_running.png
- AI Call Agent starting successfully
- "Initializing AI Call Agent with Resilience System..."
- System processing calls normally

###  circuit_breaker_open.png
- ElevenLabs returning 503 errors
- Retry logic with exponential backoff (5s, 10s, 20s)
- Circuit breaker opening after 3 failures
- "Circuit breaker ElevenLabs OPENED due to 3 failures"

###  alerts_triggered.png
- Mock alerts being sent when circuit breaker opens
- "[Mock Alert] CIRCUIT_BREAKER_OPEN: ElevenLabs circuit breaker OPENED"
- Alert confirmation: "Alert sent via MockAlertChannel"

###  health_checks.png
- Periodic health checks running
- "Running health checks for 3 services..."
- Service health status: ElevenLabs , LLM , CRM 
- "2/3 services healthy"

###  error_logs.png
- Structured JSON logs in `error_logs.json`
- Logs showing: timestamp, service, error_category, retry_count, circuit_breaker_state
- Required scenario captured: ElevenLabs 503 with 3 retries

These screenshots prove implementation of all required resilience patterns.


##  Error Flow for Required Scenario
**ElevenLabs returns 503 Service Unavailable:**

1. **Error Detection** → System detects 503 as `ServiceUnavailableError` (transient error)
2. **Retry Logic** → 3 attempts with exponential backoff (5s → 10s → 20s)
3. **Circuit Breaker** → Opens after 3 consecutive failures
4. **Alerting** → Alert sent via configured channels (Email/Telegram/Webhook)
5. **Logging** → Structured JSON log with all context data
6. **Graceful Degradation** → Current call skipped, move to next in queue
7. **Health Checks** → Continue monitoring ElevenLabs every 30s
8. **Recovery** → When healthy, circuit breaker resets (HALF_OPEN → CLOSED)
9. **Resumption** → Normal processing resumes automatically


##  Running the System
**Basic Demo**
python src/main.py

**Test the Required Scenario**
python demo_all.py


## Error Flow Explanation
Required Scenario: ElevenLabs returns 503 Service Unavailable
Error Detection:

System detects 503 as ServiceUnavailableError (transient error)

Retry Logic:

Retry up to 3 times (configurable)

Exponential backoff: 5s → 10s → 20s

Only transient errors are retried

Circuit Breaker:

After 3 failures, circuit breaker opens

State transitions: CLOSED → OPEN

Future requests fail-fast without hitting the service

Logging:

Error logged to error_logs.json with all context

Optional: Logged to Google Sheets for non-technical visibility

Alerting:

Alert sent when circuit breaker opens

Multiple channels: Email, Telegram, Webhook

Severity: HIGH for circuit breaker opening

Graceful Degradation:

Current call marked as failed

System moves to next contact in queue

Processing continues despite service failure

Health Checks:

Periodic health checks continue (every 30s)

When ElevenLabs becomes healthy again

Recovery:

Circuit breaker resets (OPEN → HALF_OPEN → CLOSED)

Normal call processing resumes

System back to full functionality



## Configuration Details
Retry Configuration
retry:
  default_max_attempts: 3
  default_initial_delay: 5.0  # Starting at 5 seconds as required
  default_backoff_factor: 2.0
  default_max_delay: 60.0




## Circuit Breaker Configuration
circuit_breaker:
  default_failure_threshold: 5
  default_reset_timeout: 60.0  # seconds
  half_open_max_requests: 1



## Alert Triggers
Circuit breaker opens: HIGH severity

Permanent failures: CRITICAL severity

Extended downtime (>5 minutes): HIGH severity

 State Persistence Method
Circuit Breaker State
In-memory state: Circuit breaker states are maintained in memory during runtime

No disk persistence: By design, for simplicity in this implementation

Recovery on restart: Services start as healthy, circuit breakers start as CLOSED

Log Persistence
File-based: All errors logged to error_logs.json

Structured format: JSON for easy parsing and analysis

Google Sheets: Optional cloud persistence for non-technical users

Why This Approach?
Simplicity: No database dependencies

Speed: In-memory state is fast

Stateless services: Each service restart is a fresh start

Observability: Logs provide complete history for debugging


## Testing the System
Run Comprehensive Tests
python test_complete.py

Test Individual Components
# Test retry logic
python demo_retry.py

# Test circuit breaker
python -c "
from src.core.circuit_breaker import CircuitBreaker
cb = CircuitBreaker('Test', failure_threshold=2)
print(f'Initial: {cb.get_state()}')
cb.record_failure(); cb.record_failure()
print(f'After failures: {cb.get_state()}')
"

 Project Structure
 ai-call-resilience/
├── src/
│   ├── core/                    # Core resilience framework
│   │   ├── exceptions.py       # Custom exception hierarchy
│   │   ├── retry.py           # Retry with exponential backoff
│   │   └── circuit_breaker.py # Circuit breaker pattern
│   │
│   ├── services/               # Mock external services
│   │   ├── elevenlabs.py      # ElevenLabs simulation (503 scenario)
│   │   ├── llm_service.py     # LLM provider simulation
│   │   └── crm_service.py     # CRM API simulation
│   │
│   ├── monitoring/             # Observability layer
│   │   ├── alerts.py          # Email/Telegram/Webhook alerts
│   │   ├── logger.py          # File + Google Sheets logging
│   │   └── health_check.py    # Periodic health checks
│   │
│   └── main.py                # Main AI Call Agent application
│
├── config/
│   └── settings.yaml          # All configuration parameters
│
├── tests/                     # Test files
├── proof/                     # Screenshots and videos (for submission)
├── requirements.txt           # Python dependencies
├── .gitignore                # Git ignore rules
└── README.md                 # This documentation



 ## Key Design Decisions
1. Separation of Concerns
Core framework (retry, circuit breaker) isolated from business logic

Service layer mock implementations for testing

Monitoring layer completely separate from processing logic

Configuration externalized in YAML files

2. No External Libraries for Resilience
Custom implementation of retry and circuit breaker

No dependencies on Resilience4j, Tenacity, Polly, etc.

Pure Python using standard libraries and asyncio

3. Configuration-Driven
All parameters configurable via YAML

No hardcoded values in business logic

Easy to adapt for different environments

4. Mock Services for Testing
Controlled failure rates for testing scenarios

No external dependencies required for testing
Repeatable test scenarios including the required 503 case

 ## Challenges Faced & Solutions
Challenge 1: Implementing HALF_OPEN State Correctly
Problem: The circuit breaker HALF_OPEN state needs to allow only limited requests to test service recovery.

Solution: Implemented a counter half_open_request_count that limits requests in HALF_OPEN state to 1 (configurable). Only after a successful request does it transition to CLOSED state.

Challenge 2: Distinguishing Transient vs Permanent Errors
Problem: Need automatic classification of errors for retry logic.

Solution: Created exception hierarchy where TransientError and PermanentError are base classes. Retry logic only retries exceptions inheriting from TransientError.

Challenge 3: Preventing Alert Spam
Problem: Circuit breaker might open/close frequently causing alert spam.

Solution: Added state transition tracking - only send alerts when circuit breaker transitions from CLOSED to OPEN state, not on every failure.

Challenge 4: Graceful Degradation Without Blocking
Problem: Need to skip failed calls without stopping entire queue.

Solution: Implemented try/except at individual call level with continue statement to move to next call on failure.

 ## Limitations
1. In-Memory State
Circuit breaker state lost on application restart

No distributed state sharing across multiple instances

Production solution: Use Redis or database for shared state

2. Mock Services
Not real integrations with ElevenLabs/LLM/CRM

Random failure simulation may not match real patterns

Production adaptation: Replace mock services with real API clients

3. Single-Threaded Processing
Calls processed sequentially in demo

Limited concurrency for high-volume scenarios

Production adaptation: Use asyncio tasks or worker pool

4. No Authentication in Mocks
Mock services don't validate API keys

Real implementation would need proper authentication headers

Production requirement: Add OAuth2 or API key authentication

 Future Improvements
1. Distributed Circuit Breaker
Use Redis for shared circuit breaker state

Support multiple agent instances

Global service health visibility

2. Advanced Alert Routing
Different alerts to different teams based on service

Escalation policies for unacknowledged alerts

Alert grouping and deduplication

3. Performance Metrics
Track call success rates per service

Service latency monitoring and percentiles

Circuit breaker effectiveness metrics

4. Configuration Hot Reload
Reload configuration without restarting the agent

Dynamic adjustment of parameters based on load

A/B testing for different resilience strategies

## Proof of Execution
Screenshots and videos are available in the /proof/ directory:

proof/logs_screenshot.png - JSON logs from error_logs.json

proof/circuit_breaker_open.png - Circuit breaker opening during 503 scenario

proof/alerts_working.png - Mock alerts being triggered

Project flow from call queue to completion

How errors move through the resilience system

Duplicate prevention (no call processed twice)

What happens when script is run twice (idempotent processing)


 Example Log Output
{
  "timestamp": "2024-01-30T10:30:45.123456",
  "level": "ERROR",
  "service": "ElevenLabs",
  "error_category": "TRANSIENT",
  "error_message": "ElevenLabs service unavailable (503)",
  "retry_count": 3,
  "circuit_breaker_state": "OPEN",
  "context": {
    "call_id": 2,
    "contact": "Jane Smith",
    "phone": "+0987654321",
    "event": "CIRCUIT_BREAKER_OPENED"
  }
}


## Author
Saloni Gupta
Email: salonigupta01230@gmail.com
GitHub: https://github.com/salonigupta1629/ai-call-resilience.git

## License
This project is part of the AI Call Agent Resilience System assessment. All code and documentation are provided for evaluation purposes.