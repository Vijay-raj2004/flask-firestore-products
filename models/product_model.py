from datetime import datetime, timezone

COLLECTION_NAME = "Product"

REQUIRED_FIELDS_ON_CREATE = ["name", "sku", "category", "price"]
EDITABLE_FIELDS = ["name", "sku", "category", "price", "stock_quantity"]


def validate_create_payload(data):
    """Returns a list of missing/invalid field names. Empty list means valid."""
    errors = []
    if not data:
        return ["request body is empty or not valid JSON"]

    for field in REQUIRED_FIELDS_ON_CREATE:
        if field not in data or data.get(field) in (None, ""):
            errors.append(f"'{field}' is required")

    if "price" in data and data.get("price") is not None:
        try:
            float(data["price"])
        except (TypeError, ValueError):
            errors.append("'price' must be a number")

    if "stock_quantity" in data and data.get("stock_quantity") is not None:
        try:
            int(data["stock_quantity"])
        except (TypeError, ValueError):
            errors.append("'stock_quantity' must be an integer")

    return errors


def build_product_document(data):
    """Builds a clean dict for a new product document."""
    return {
        "name": data["name"],
        "sku": data["sku"],
        "category": data["category"],
        "price": float(data["price"]),
        "stock_quantity": int(data.get("stock_quantity", 0)),
        "created_at": datetime.now(timezone.utc).isoformat(),
    }


def build_update_document(data):
    """Builds a dict containing only allowed, provided fields for an update."""
    update_data = {}
    for field in EDITABLE_FIELDS:
        if field in data and data[field] is not None:
            if field == "price":
                update_data[field] = float(data[field])
            elif field == "stock_quantity":
                update_data[field] = int(data[field])
            else:
                update_data[field] = data[field]

    if update_data:
        update_data["updated_at"] = datetime.now(timezone.utc).isoformat()

    return update_data


def serialize_product(doc_id, doc_dict):
    """Attaches the Firestore document ID to the product dict for API responses."""
    result = {"id": doc_id}
    result.update(doc_dict)
    return result
