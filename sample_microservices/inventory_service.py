INVENTORY = {"SKU-101": 5, "SKU-102": 0}


def reserve_stock(sku: str, quantity: int) -> dict:
    """Reserve inventory for an order; raises RuntimeError if out of stock."""
    available = INVENTORY.get(sku, 0)
    if available < quantity:
        raise RuntimeError(f"Insufficient stock for {sku}: requested {quantity}, available {available}")
    INVENTORY[sku] = available - quantity
    return {"sku": sku, "reserved": quantity, "remaining": INVENTORY[sku]}


def release_stock(sku: str, quantity: int) -> dict:
    """Release previously reserved inventory back to pool."""
    INVENTORY[sku] = INVENTORY.get(sku, 0) + quantity
    return {"sku": sku, "remaining": INVENTORY[sku]}
