from flask import request, jsonify
from config.firebase_config import db
from models.product_model import (
    COLLECTION_NAME,
    validate_create_payload,
    build_product_document,
    build_update_document,
    serialize_product,
)

DEFAULT_PAGE_SIZE = 10
MAX_PAGE_SIZE = 50


def create_product():
    data = request.get_json(silent=True)

    errors = validate_create_payload(data)
    if errors:
        return jsonify({"error": "Validation failed", "details": errors}), 400

    try:
        product_doc = build_product_document(data)
        _, doc_ref = db.collection(COLLECTION_NAME).add(product_doc)
        return jsonify(serialize_product(doc_ref.id, product_doc)), 201
    except Exception as exc:
        return jsonify({"error": "Failed to create product", "details": str(exc)}), 500


def get_products():
    """
    Supports:
      GET /products
      GET /products?sku=ABC123
      GET /products?category=Electronics
      GET /products?page_size=10&start_after=<doc_id>
    sku and category are treated as exact-match filters; only one is applied
    at a time, with sku taking precedence if both are supplied.
    """
    try:
        sku = request.args.get("sku")
        category = request.args.get("category")

        try:
            page_size = int(request.args.get("page_size", DEFAULT_PAGE_SIZE))
        except ValueError:
            return jsonify({"error": "'page_size' must be an integer"}), 400
        page_size = max(1, min(page_size, MAX_PAGE_SIZE))

        start_after_id = request.args.get("start_after")

        query = db.collection(COLLECTION_NAME)

        if sku:
            query = query.where("sku", "==", sku)
        elif category:
            query = query.where("category", "==", category)

        query = query.order_by("name").limit(page_size)

        if start_after_id:
            cursor_doc = db.collection(COLLECTION_NAME).document(start_after_id).get()
            if cursor_doc.exists:
                query = query.start_after(cursor_doc)

        docs = list(query.stream())
        products = [serialize_product(doc.id, doc.to_dict()) for doc in docs]

        next_start_after = docs[-1].id if len(docs) == page_size else None

        return jsonify({
            "products": products,
            "count": len(products),
            "next_start_after": next_start_after,
        }), 200

    except Exception as exc:
        return jsonify({"error": "Failed to fetch products", "details": str(exc)}), 500


def get_product_by_id(id):
    try:
        doc = db.collection(COLLECTION_NAME).document(id).get()
        if not doc.exists:
            return jsonify({"error": "Product not found"}), 404
        return jsonify(serialize_product(doc.id, doc.to_dict())), 200
    except Exception as exc:
        return jsonify({"error": "Failed to fetch product", "details": str(exc)}), 500


def update_product(id):
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Request body is empty or not valid JSON"}), 400

    try:
        doc_ref = db.collection(COLLECTION_NAME).document(id)
        doc = doc_ref.get()
        if not doc.exists:
            return jsonify({"error": "Product not found"}), 404

        update_data = build_update_document(data)
        if not update_data:
            return jsonify({"error": "No valid fields supplied to update"}), 400

        doc_ref.update(update_data)
        updated_doc = doc_ref.get()
        return jsonify(serialize_product(updated_doc.id, updated_doc.to_dict())), 200

    except Exception as exc:
        return jsonify({"error": "Failed to update product", "details": str(exc)}), 500


def delete_product(id):
    try:
        doc_ref = db.collection(COLLECTION_NAME).document(id)
        doc = doc_ref.get()
        if not doc.exists:
            return jsonify({"error": "Product not found"}), 404

        doc_ref.delete()
        return jsonify({"message": "Product deleted"}), 200

    except Exception as exc:
        return jsonify({"error": "Failed to delete product", "details": str(exc)}), 500
