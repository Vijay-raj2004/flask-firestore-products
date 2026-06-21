Flask + Firebase Firestore — Product CRUD API

A Flask REST API that performs full CRUD operations on a `Product` collection in Firebase Firestore, with search by SKU/category and cursor-based pagination.

Features

- Create a product
- Fetch all products (search by SKU or category, with pagination)
- Fetch a single product by ID
- Update a product (price, stock, name, category, SKU)
- Delete a product
- Input validation on create/update with structured error responses

Tech Stack

- Python
- Flask
- Firebase Firestore (via Firebase Admin SDK)

Project Structure

```
flask-firestore-products/
├── app.py
├── config/
│   ├── __init__.py
│   └── firebase_config.py
├── routes/
│   ├── __init__.py
│   └── product_routes.py
├── models/
│   ├── __init__.py
│   └── product_model.py
├── requirements.txt
├── postman_collection.json
├── serviceAccountKey.json   # not committed
└── .gitignore
```

Setup Instructions

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd flask-firestore-products
   ```

2. **Create and activate a virtual environment**
   ```bash
   python -m venv venv

   # Windows
   venv\Scripts\activate

   # Mac/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Add your Firebase service account key**
   Place your `serviceAccountKey.json` file in the project root (see Firestore Configuration Steps below).

5. **Run the app**
   ```bash
   python app.py
   ```
   The server starts at `http://localhost:5050`.

Firestore Configuration Steps

1. Go to the [Firebase Console](https://console.firebase.google.com/) and create a new project.
2. Go to **Build → Firestore Database → Create database**, pick a region, and start in test mode (or production mode with appropriate rules).
3. Go to **Project Settings → Service accounts**, click **Generate new private key**, and download the JSON file.
4. Rename the downloaded file to `serviceAccountKey.json` and place it in the project root.
5. `serviceAccountKey.json` is already listed in `.gitignore` — never commit this file, it grants admin access to your Firestore project.

`config/firebase_config.py` initializes the connection:

```python
import firebase_admin
from firebase_admin import credentials, firestore

cred = credentials.Certificate("serviceAccountKey.json")
firebase_admin.initialize_app(cred)

db = firestore.client()
```

Data Model

Each document in the `Product` collection has the shape:

| Field | Type | Notes |
|---|---|---|
| `name` | string | required on create |
| `sku` | string | required on create, used for search |
| `category` | string | required on create, used for search |
| `price` | number | required on create |
| `stock_quantity` | integer | optional, defaults to 0 |
| `created_at` | string (ISO 8601) | set automatically |
| `updated_at` | string (ISO 8601) | set automatically on update |

## API Documentation

Base URL: `http://localhost:5050`

### Create Product

`POST /products`

Request body:
```json
{
  "name": "Wireless Mouse",
  "sku": "WM-2026-01",
  "category": "Electronics",
  "price": 799.00,
  "stock_quantity": 50
}
```

Response: `201 Created`
```json
{
  "id": "8gN2pQrXzVmFh3KbWzLs",
  "name": "Wireless Mouse",
  "sku": "WM-2026-01",
  "category": "Electronics",
  "price": 799.0,
  "stock_quantity": 50,
  "created_at": "2026-06-20T05:12:33.214501+00:00"
}
```

Response on missing/invalid fields: `400 Bad Request`
```json
{
  "error": "Validation failed",
  "details": ["'sku' is required", "'price' must be a number"]
}
```

---

### Get All Products (with search + pagination)

`GET /products`

Query parameters (all optional):
| Param | Description |
|---|---|
| `sku` | Filter by exact SKU match |
| `category` | Filter by exact category match (ignored if `sku` is also given) |
| `page_size` | Number of results per page (default: 10, max: 50) |
| `start_after` | Document ID to start the next page after (cursor-based pagination) |

Example: `GET /products?category=Electronics&page_size=5`

Response: `200 OK`
```json
{
  "products": [
    {
      "id": "8gN2pQrXzVmFh3KbWzLs",
      "name": "Wireless Mouse",
      "sku": "WM-2026-01",
      "category": "Electronics",
      "price": 799.0,
      "stock_quantity": 50,
      "created_at": "2026-06-20T05:12:33.214501+00:00"
    }
  ],
  "count": 1,
  "next_start_after": "8gN2pQrXzVmFh3KbWzLs"
}
```

`next_start_after` is `null` when there are no more pages.

---

### Get Product by ID

`GET /products/<id>`

Response: `200 OK`
```json
{
  "id": "8gN2pQrXzVmFh3KbWzLs",
  "name": "Wireless Mouse",
  "sku": "WM-2026-01",
  "category": "Electronics",
  "price": 799.0,
  "stock_quantity": 50,
  "created_at": "2026-06-20T05:12:33.214501+00:00"
}
```

Response if not found: `404 Not Found`
```json
{ "error": "Product not found" }
```

---

### Update Product

`PUT /products/<id>`

Request body (only fields to update — any of `name`, `sku`, `category`, `price`, `stock_quantity`):
```json
{ "price": 749.00, "stock_quantity": 45 }
```

Response: `200 OK`
```json
{
  "id": "8gN2pQrXzVmFh3KbWzLs",
  "name": "Wireless Mouse",
  "sku": "WM-2026-01",
  "category": "Electronics",
  "price": 749.0,
  "stock_quantity": 45,
  "created_at": "2026-06-20T05:12:33.214501+00:00",
  "updated_at": "2026-06-20T05:20:01.884213+00:00"
}
```

Response if not found: `404 Not Found`
```json
{ "error": "Product not found" }
```

---

### Delete Product

`DELETE /products/<id>`

Response: `200 OK`
```json
{ "message": "Product deleted" }
```

Response if not found: `404 Not Found`
```json
{ "error": "Product not found" }
```

---

## Postman Collection

Import `postman_collection.json` into Postman. It includes requests for all endpoints above, plus a `base_url` and `product_id` collection variable you can update after creating a product.
