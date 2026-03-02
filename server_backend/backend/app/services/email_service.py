from app.agents.email_agent import EmailNotificationAgent

def send_case_email(data):
    agent = EmailNotificationAgent()
    
    # Map the data to the agent's expected format
    agent_data = {
        "case_id": data["case_id"],
        "victim_email": data["email"],
        "trigger_type": "update",  # Assuming 'update' for analyzed cases
        "case_status": data["case_status"],
        "case_link": "#"  # Placeholder link
    }
    
    agent.process_event(agent_data)
    return True  # Assuming success for simplicity

