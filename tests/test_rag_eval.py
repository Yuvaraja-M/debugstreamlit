import pytest
from app.rag.vector_store import hybrid_search_code

GOLDEN_CASES = [
    ("Payment processing failed: ConnectionTimeout", "call_payment_gateway"),
    ("Insufficient stock for SKU-102", "reserve_stock"),
    ("Invalid or missing authentication token", "verify_token"),
    ("Send order confirmation email via SMTP", "send_order_confirmation"),

]
@pytest.mark.parametrize("query,expected_fn", GOLDEN_CASES)
def test_hybrid_search_recall_at_3(query: str,expected_fn: str):
    matches = hybrid_search_code(query=query,n_results=3)
    returned_fns = [m['metadata']['function_name']for m in matches]
    assert expected_fn in returned_fns, (
        f"Expected '{expected_fn}' in top 3 for '{query}', got {returned_fns}"
    )    