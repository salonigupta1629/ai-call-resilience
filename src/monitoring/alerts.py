"""
Alert system for critical failures.
Supports multiple channels: Email, Telegram, Webhook.
"""

import smtplib
import requests
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import List, Dict, Any, Optional
from datetime import datetime
import json


class AlertManager:
    """Manages alert delivery through multiple channels"""
    
    def __init__(self):
        self.channels = []
        self.alert_history = []
    
    def add_channel(self, channel):
        """Add an alert channel"""
        self.channels.append(channel)
    
    def send_alert(
        self, 
        alert_type: str, 
        message: str, 
        severity: str = "HIGH",
        metadata: Optional[Dict] = None
    ):
        """Send alert through all configured channels"""
        alert_data = {
            "alert_type": alert_type,
            "message": message,
            "severity": severity,
            "timestamp": datetime.now().isoformat(),
            "metadata": metadata or {}
        }
        
        self.alert_history.append(alert_data)
        
        # Send through all channels
        for channel in self.channels:
            try:
                channel.send(alert_data)
                print(f" Alert sent via {channel.__class__.__name__}: {alert_type}")
            except Exception as e:
                print(f" Failed to send alert via {channel.__class__.__name__}: {e}")
        
        return alert_data
    
    def get_recent_alerts(self, limit: int = 10) -> List[Dict]:
        """Get recent alerts"""
        return self.alert_history[-limit:]


class EmailAlertChannel:
    """Email alert channel using SMTP"""
    
    def __init__(
        self,
        smtp_server: str,
        port: int,
        sender: str,
        password: str,
        recipients: List[str],
        use_tls: bool = True
    ):
        self.smtp_server = smtp_server
        self.port = port
        self.sender = sender
        self.password = password
        self.recipients = recipients
        self.use_tls = use_tls
    
    def send(self, alert_data: Dict[str, Any]):
        """Send email alert"""
        # Create message
        msg = MIMEMultipart()
        msg['Subject'] = f"[{alert_data['severity']}] AI Call Agent Alert: {alert_data['alert_type']}"
        msg['From'] = self.sender
        msg['To'] = ', '.join(self.recipients)
        
        # Create HTML content
        html = f"""
        <html>
        <body>
            <h2> AI Call Agent Alert</h2>
            <p><strong>Type:</strong> {alert_data['alert_type']}</p>
            <p><strong>Severity:</strong> {alert_data['severity']}</p>
            <p><strong>Time:</strong> {alert_data['timestamp']}</p>
            <p><strong>Message:</strong> {alert_data['message']}</p>
            <hr>
            <p><em>This is an automated alert from the AI Call Agent Resilience System</em></p>
        </body>
        </html>
        """
        
        msg.attach(MIMEText(html, 'html'))
        
        # Send email
        if self.use_tls:
            with smtplib.SMTP_SSL(self.smtp_server, self.port) as server:
                server.login(self.sender, self.password)
                server.send_message(msg)
        else:
            with smtplib.SMTP(self.smtp_server, self.port) as server:
                server.starttls()
                server.login(self.sender, self.password)
                server.send_message(msg)


class TelegramAlertChannel:
    """Telegram bot alert channel"""
    
    def __init__(self, bot_token: str, chat_id: str):
        self.bot_token = bot_token
        self.chat_id = chat_id
        self.base_url = f"https://api.telegram.org/bot{bot_token}"
    
    def send(self, alert_data: Dict[str, Any]):
        """Send Telegram alert"""
        # Format message with emojis based on severity
        emoji = "🔴" if alert_data['severity'] == "CRITICAL" else "🟡" if alert_data['severity'] == "HIGH" else "🔵"
        
        text = f"""
{emoji} *{alert_data['severity']} Alert*
*Type*: {alert_data['alert_type']}
*Time*: {alert_data['timestamp']}
*Message*: {alert_data['message']}
"""
        
        # Send message
        try:
            response = requests.post(
                f"{self.base_url}/sendMessage",
                json={
                    "chat_id": self.chat_id,
                    "text": text,
                    "parse_mode": "Markdown"
                },
                timeout=5
            )
            response.raise_for_status()
        except Exception as e:
            print(f" Failed to send Telegram alert: {e}")


class WebhookAlertChannel:
    """Generic webhook alert channel"""
    
    def __init__(self, webhook_url: str, headers: Optional[Dict] = None):
        self.webhook_url = webhook_url
        self.headers = headers or {"Content-Type": "application/json"}
    
    def send(self, alert_data: Dict[str, Any]):
        """Send webhook alert"""
        try:
            response = requests.post(
                self.webhook_url,
                json=alert_data,
                headers=self.headers,
                timeout=5
            )
            response.raise_for_status()
        except Exception as e:
            print(f" Failed to send webhook alert: {e}")


class MockAlertChannel:
    """Mock alert channel for testing (no actual alerts sent)"""
    
    def __init__(self, name: str = "Mock"):
        self.name = name
        self.sent_alerts = []
    
    def send(self, alert_data: Dict[str, Any]):
        """Mock sending alert"""
        self.sent_alerts.append(alert_data)
        print(f"[Mock Alert] {alert_data['alert_type']}: {alert_data['message']}")
