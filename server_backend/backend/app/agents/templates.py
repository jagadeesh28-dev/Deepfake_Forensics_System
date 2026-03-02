# Email Templates for Forensic Case System

TEMPLATE_SUBMISSION_CONFIRMATION = {
    "subject": "Case Submitted Successfully – Reference ID {case_id}",
    "body": """
<html>
  <body style="font-family: Arial, sans-serif; color: #333;">
    <h3>Case Submitted Successfully</h3>

    <p>Your case has been received and is now in our system.</p>

    <p><strong>Case ID:</strong> {case_id}</p>

    <p>
      Our team will review the submission carefully.
      You will be notified when there is an update.
    </p>

    <p>
      You do not need to take any action at this time.
    </p>

    <p style="font-size: 12px; color: #666;">
      This is an automated message. Please do not reply.
    </p>
  </body>
</html>
"""
}

TEMPLATE_UNDER_REVIEW = {
    "subject": "Case Update – Under Review ({case_id})",
    "body": """
<html>
  <body style="font-family: Arial, sans-serif; color: #333;">
    <h3>Case Status Update</h3>

    <p>Your case has been received and is under review.</p>

    <p><strong>Case ID:</strong> {case_id}</p>

    <p>You will be notified once review is complete.</p>

    <p style="font-size: 12px; color: #666;">
      Your privacy is protected. No content is shared externally.
    </p>
  </body>
</html>
"""
}

TEMPLATE_ACTION_REQUIRED = {
    "subject": "Action Required – Case Confirmation Needed",
    "body": """
<html>
  <body style="font-family: Arial, sans-serif; color: #333;">
    <h3>Confirmation Required</h3>

    <p>
      A review has been completed for your case.
      We need a brief confirmation from you.
    </p>

    <p><strong>Case ID:</strong> {case_id}</p>

    <p>
      Please click the link below to continue:
    </p>

    <p>
      <a href="{case_link}">View Case Confirmation</a>
    </p>

    <p style="font-size: 12px; color: #666;">
      This link is secure and expires automatically.
    </p>
  </body>
</html>
"""
}

TEMPLATE_CASE_CLOSED = {
    "subject": "Case Closed – {case_id}",
    "body": """
<html>
  <body style="font-family: Arial, sans-serif; color: #333;">
    <h3>Case Closed</h3>

    <p>Your case has been successfully processed.</p>

    <p><strong>Case ID:</strong> {case_id}</p>

    <p>
      No further action is required.
      All associated data will be securely removed.
    </p>

    <p style="font-size: 12px; color: #666;">
      Thank you for using our platform.
    </p>
  </body>
</html>
"""
}

def get_template_by_trigger(trigger_type: str, status: str = None) -> dict:
    """
    Returns the appropriate template dict (subject, body) based on trigger/status.
    
    Trigger Logic:
    - case_created -> TEMPLATE_SUBMISSION_CONFIRMATION
    - status="under_review" -> TEMPLATE_UNDER_REVIEW
    - status="needs_confirmation" -> TEMPLATE_ACTION_REQUIRED
    - status="closed" -> TEMPLATE_CASE_CLOSED
    """
    if trigger_type == "case_created":
        return TEMPLATE_SUBMISSION_CONFIRMATION
    
    if status == "under_review":
        return TEMPLATE_UNDER_REVIEW
    elif status == "needs_confirmation":
        return TEMPLATE_ACTION_REQUIRED
    elif status == "closed":
        return TEMPLATE_CASE_CLOSED
    
    return None
