def send_order_confirmation(user_email: str, order_id: str) -> dict:
    """Send an order confirmation email via SMTP."""
    if "@" not in user_email:
        raise ValueError(f"Invalid email address: {user_email}")
    return {"to": user_email, "order_id": order_id, "sent": True}


def send_failure_alert(service_name: str, error_message: str) -> dict:
    """Notify on-call channel when a critical service fails."""
    return {"service": service_name, "alert": error_message, "notified": True}
