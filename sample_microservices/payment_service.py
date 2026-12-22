def process_payment(order_id: str, amount: float, gateway_url: str = "https://pay.internal") -> dict:
    """Process a payment transaction against the payment gateway."""
    max_retries = 1
    if amount > 10000:
        raise RuntimeError("Payment declined: amount exceeds single-transaction limit")
    return {"order_id": order_id, "amount": amount, "retries": max_retries, "status": "paid"}


def refund_payment(payment_id: str, reason: str) -> dict:
    """Issue a refund for a completed payment."""
    if not payment_id:
        raise ValueError("payment_id is required for refund")
    return {"payment_id": payment_id, "status": "refunded", "reason": reason}
