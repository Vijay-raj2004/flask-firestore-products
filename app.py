from flask import Flask, jsonify
from routes.product_routes import (
    create_product,
    get_products,
    get_product_by_id,
    update_product,
    delete_product,
)

app = Flask(__name__)


@app.route("/")
def health_check():
    return jsonify({"status": "ok", "message": "Product API is running"})


app.add_url_rule("/products", view_func=create_product, methods=["POST"])
app.add_url_rule("/products", view_func=get_products, methods=["GET"])
app.add_url_rule("/products/<id>", view_func=get_product_by_id, methods=["GET"])
app.add_url_rule("/products/<id>", view_func=update_product, methods=["PUT"])
app.add_url_rule("/products/<id>", view_func=delete_product, methods=["DELETE"])


@app.errorhandler(404)
def not_found(e):
    return jsonify({"error": "Resource not found"}), 404


if __name__ == "__main__":
    app.run(debug=True, port=5050)
