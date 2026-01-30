"""
Logging system for error recovery.
Logs to both local file and Google Sheets (optional).
"""

import json
import logging
from datetime import datetime
from typing import Dict, Any, Optional

class ResilienceLogger:
    """
    Handles structured logging for the resilience system.
    Logs to local file with structured JSON format.
    """
    
    def __init__(self, log_file: str = "error_logs.json"):
        self.log_file = log_file
        
        self.logger = logging.getLogger("resilience")
        self.logger.setLevel(logging.INFO)
        
        self.logger.handlers.clear()
        
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(logging.INFO)
        
        class JsonFormatter(logging.Formatter):
            def format(self, record):
                log_data = {
                    "timestamp": datetime.now().isoformat(),
                    "level": record.levelname,
                    "service": getattr(record, 'service', 'unknown'),
                    "error_category": getattr(record, 'error_category', 'unknown'),
                    "error_message": record.getMessage(),
                    "retry_count": getattr(record, 'retry_count', 0),
                    "circuit_breaker_state": getattr(record, 'circuit_breaker_state', 'N/A'),
                    "context": getattr(record, 'context', {})
                }
                return json.dumps(log_data)
        
        file_handler.setFormatter(JsonFormatter())
        self.logger.addHandler(file_handler)
        
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_formatter = logging.Formatter(
            '%(asctime)s - %(levelname)s - %(service)s - %(message)s'
        )
        console_handler.setFormatter(console_formatter)
        self.logger.addHandler(console_handler)
    
    def log_error(
        self,
        service_name: str,
        error_category: str,
        error_message: str,
        retry_count: int = 0,
        circuit_breaker_state: str = "N/A",
        context: Optional[Dict[str, Any]] = None
    ):
        """
        Log an error with structured data.
        
        Args:
            service_name: Name of the service that failed
            error_category: Type of error (TRANSIENT, PERMANENT, etc.)
            error_message: Description of the error
            retry_count: Number of retry attempts made
            circuit_breaker_state: Current circuit breaker state
            context: Additional context data
        """
        extra = {
            'service': service_name,
            'error_category': error_category,
            'retry_count': retry_count,
            'circuit_breaker_state': circuit_breaker_state,
            'context': context or {}
        }
        
        self.logger.error(error_message, extra=extra)
    
    def log_event(
        self,
        event_type: str,
        message: str,
        service_name: str = "system",
        context: Optional[Dict[str, Any]] = None
    ):
        """Log a system event (not an error)."""
        extra = {
            'service': service_name,
            'error_category': 'EVENT',
            'retry_count': 0,
            'circuit_breaker_state': 'N/A',
            'context': {'event_type': event_type, **(context or {})}
        }
        self.logger.info(message, extra=extra)
    
    def get_recent_logs(self, count: int = 10) -> list:
        """Read recent logs from the log file."""
        try:
            with open(self.log_file, 'r') as f:
                lines = f.readlines()
                logs = [json.loads(line.strip()) for line in lines[-count:] if line.strip()]
                return logs
        except (FileNotFoundError, json.JSONDecodeError):
            return []


class GoogleSheetsLogger:
    """
    Optional: Log to Google Sheets for non-technical visibility.
    This would require Google Sheets API setup.
    """
    
    def __init__(self, spreadsheet_id: Optional[str] = None):
        self.spreadsheet_id = spreadsheet_id
        self.initialized = False
        
        if spreadsheet_id:
            print(f"Google Sheets logging configured for spreadsheet: {spreadsheet_id}")
            print("Note: Actual Google Sheets integration requires additional setup.")
            self.initialized = True
    
    def log_to_sheets(self, log_data: Dict[str, Any]):
        """Send log data to Google Sheets."""
        if not self.initialized:
            return
        
        print(f"[Google Sheets] Would log: {log_data}")
