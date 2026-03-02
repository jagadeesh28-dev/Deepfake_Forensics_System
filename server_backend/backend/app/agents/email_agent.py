import logging
import time
import os
import json
from .templates import get_template_by_trigger

# Setup Secure Logging
# Ensure logs directory exists
LOG_DIR = 'logs'
if not os.path.exists(LOG_DIR):
    os.makedirs(LOG_DIR)

logging.basicConfig(
    filename=os.path.join(LOG_DIR, 'agent_activity.log'),
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

class EmailNotificationAgent:
    def _init_(self):
        self.processed_cases = set() # Simple in-memory de-duplication
    
    def log_transaction(self, case_id, status, details=""):
        """
        Securely logs the transaction. 
        CRITICAL: Never log PII or email content.
        """
        logging.info(f"CaseID: {case_id} | Status: {status} | Details: {details}")

    def should_send_email(self, data):
        """
        Determines if an email should be sent based on business rules.
        """
        case_id = data.get('case_id')
        trigger_type = data.get('trigger_type') # e.g., case_created
        status = data.get('case_status')
        
        # Unique identifier for this specific event to prevent duplicates
        event_id = f"{case_id}{trigger_type}{status}"

        # 1. Check for duplicates
        if event_id in self.processed_cases:
            self.log_transaction(case_id, "SKIPPED", "Duplicate event detected")
            return False

        # 2. Check strict trigger conditions
        # Allowed triggers logic is handled in templates.py essentially, 
        # but we double check if we get a valid template.
        template = get_template_by_trigger(trigger_type, status)
        if not template:
            self.log_transaction(case_id, "SKIPPED", f"No matching template for Trigger: {trigger_type}, Status: {status}")
            return False

        self.processed_cases.add(event_id)
        return True

    def format_email(self, data, template):
        """
        Formats the email safely.
        """
        # Safe string formatting
        try:
            subject = template['subject'].format(case_id=data.get('case_id'))
            body = template['body'].format(
                case_id=data.get('case_id'),
                case_status=data.get('case_status'),
                case_link=data.get('case_link', '#') # Default to # if missing, though should be there for action_required
            )
            return subject, body
        except KeyError as e:
            self.log_transaction(data.get('case_id'), "ERROR", f"Missing data for template formatting: {e}")
            return None, None

    def send_email(self, recipient, subject, body, case_id):
        """
        Mocks sending an email securely.
        Includes retry logic.
        """
        max_retries = 1
        attempt = 0
        
        while attempt <= max_retries:
            try:
                # --- MOCK SENDING LOGIC ---
                # In a real system, this would be an SMTP call.
                # For safety/demo, we print to a separate safe file or console.
                # We do NOT log the body to the main log file to avoid PII leak assurance.
                
                # Simulating a check for empty recipient
                if not recipient:
                    raise ValueError("Empty recipient")

                print(f"--- [MOCK EMAIL SENT] ---\nTo: {recipient}\nSubject: {subject}\nData: [HIDDEN BODY]\n-------------------------")
                
                self.log_transaction(case_id, "SENT", "Email delivered successfully")
                return True

            except Exception as e:
                attempt += 1
                self.log_transaction(case_id, "WARNING", f"Send attempt {attempt} failed: {e}")
                
                if attempt <= max_retries:
                    time.sleep(1) # Reduced from 5 mins to 1s for demo purposes. Real: time.sleep(300)
                else:
                    self.log_transaction(case_id, "FAILED", "Max retries reached. Email not sent.")
                    return False
        return False

    def process_event(self, data):
        """
        Main entry point for the agent.
        """
        case_id = data.get('case_id')
        victim_email = data.get('victim_email')

        if not self.should_send_email(data):
            return

        trigger_type = data.get('trigger_type')
        status = data.get('case_status')
        template = get_template_by_trigger(trigger_type, status)

        subject, body = self.format_email(data, template)
        
        if subject and body:
            self.send_email(victim_email, subject, body, case_id)

if __name__ == "_main_":
    # Quick functional test
    agent = EmailNotificationAgent()
    
    # Test 1: New Case
    data1 = {
        "case_id": "C-1001",
        "victim_email": "victim@example.com",
        "trigger_type": "case_created",
        "case_status": "open",
        "case_link": "https://secure.system.com/case/C-1001"
    }
    print("Processing Data 1...")
    agent.process_event(data1)

    # Test 2: Action Required
    data2 = {
        "case_id": "C-1001",
        "victim_email": "victim@example.com",
        "trigger_type": "update",
        "case_status": "needs_confirmation",
        "case_link": "https://secure.system.com/confirm/C-1001"
    }
    print("\nProcessing Data 2...")
    agent.process_event(data2)
