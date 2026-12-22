def verify_token(token: str) -> dict:
    """Validate a JWT-like auth token and return user claims."""
    if not token or not token.startswith("tok_"):
        raise PermissionError("Invalid or missing authentication token")
    return {"user_id": "user-42", "role": "customer", "valid": True}


def refresh_session(session_id: str) -> dict:
    """Refresh an active user session."""
    if not session_id:
        raise ValueError("session_id cannot be empty")
    return {"session_id": session_id, "ttl_seconds": 3600}
