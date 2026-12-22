import time


def create_order(user_id: str, item_id: str, amount: float) -> dict:
    """Create an order and charge payment with a 2-second timeout."""
    timeout_seconds = 2
    if amount <= 0:
        raise ValueError("Order amount must be positive")

    # Simulates calling payment_service with a strict 2s timeout
    payment_result = call_payment_gateway(user_id, amount, timeout=timeout_seconds)
    return {"order_id": "ORD-1001", "status": "confirmed", "payment": payment_result}


def call_payment_gateway(user_id: str, amount: float, timeout: int = 2) -> dict:
    """Call external payment endpoint; raises ConnectionTimeout if slow."""
    if timeout < 5:
        raise TimeoutError(f"Payment processing failed: ConnectionTimeout after {timeout}s")
    return {"charged": amount, "user_id": user_id}
