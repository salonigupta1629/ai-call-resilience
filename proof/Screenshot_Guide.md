# Screenshot Guide for Proof of Execution

## Required Screenshots (5 total):

### 1. System Running Successfully
**When**: At the start of `python3 src/main.py`
**What to capture**: 
- " Initializing AI Call Agent with Resilience System..."
- " AI Call Agent initialized successfully"
- " Starting AI Call Agent with Complete Resilience System"

### 2. Circuit Breaker Opening
**When**: When ElevenLabs fails multiple times
**What to capture**:
- " Attempt 1 failed: ElevenLabs service unavailable (503)"
- " All 3 attempts failed"
- " ElevenLabs circuit breaker OPENED after 3 failures"
- "Circuit breaker ElevenLabs OPENED due to 3 failures"

### 3. Alerts Being Triggered
**When**: After circuit breaker opens
**What to capture**:
- "[Mock Alert] CIRCUIT_BREAKER_OPEN: ElevenLabs circuit breaker OPENED..."
- " Alert sent via MockAlertChannel: CIRCUIT_BREAKER_OPEN"

### 4. Error Logs in error_logs.json
**When**: After system runs
**What to capture**:
- Run: `cat error_logs.json`
- Show JSON structure with: timestamp, service, error_category, retry_count, circuit_breaker_state

### 5. Health Checks Running
**When**: During system execution
**What to capture**:
- " Running health checks for 3 services..."
- " Health check manager started"
- "1/3 services healthy" (or similar)

## How to Take Screenshots:
1. **On Ubuntu**: Press `Print Screen` key or use `Shift + Ctrl + Alt + R`
2. **Save as**: system_running.png, circuit_breaker.png, alerts.png, logs.png, health_checks.png
3. **Place in**: `/proof/` folder

## Example Terminal Output to Capture:
AI Call Agent Resilience System
==================================================
 Processing call to John Doe...
 Attempt 1 failed: ElevenLabs service unavailable (503)
 Retrying in 5.0 seconds...
 ElevenLabs circuit breaker OPENED after 3 failures
[Mock Alert] CIRCUIT_BREAKER_OPEN: ElevenLabs circuit breaker OPENED...
 Running health checks for 3 services...
 Logs saved to: error_logs.json


