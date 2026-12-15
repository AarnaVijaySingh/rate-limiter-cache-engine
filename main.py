"""Flask API demonstrating rate limiting and an LRU cache."""
from flask import Flask, jsonify, request

from cache import LRUCache
from rate_limiter import RateLimiter

app = Flask(__name__)

rate_limiter = RateLimiter(max_requests=5, window_seconds=60)
cache = LRUCache(capacity=5)

# Demo data stands in for a database.
PRODUCTS = {
    1: {"id": 1, "name": "Laptop", "price": 65000},
    2: {"id": 2, "name": "Phone", "price": 30000},
    3: {"id": 3, "name": "Keyboard", "price": 2000},
    4: {"id": 4, "name": "Monitor", "price": 15000},
    5: {"id": 5, "name": "Mouse", "price": 800},
}


@app.before_request
def enforce_rate_limit():
    # This demo uses a caller-supplied ID. In production, use an authenticated
    # identity and a shared rate-limit store such as Redis.
    if request.path == "/stats":
        return None

    user_id = request.headers.get("X-User-ID", "anonymous")
    if not rate_limiter.is_allowed(user_id):
        return jsonify({
            "error": "rate_limit_exceeded",
            "message": "Too many requests. Try again later.",
        }), 429

    return None


@app.get("/")
def home():
    return jsonify({
        "name": "Rate Limiter + LRU Cache API",
        "status": "running",
        "endpoints": [
            "GET /products/<product_id>",
            "GET /stats",
            "DELETE /cache/<product_id>",
        ],
    })


@app.get("/products/<int:product_id>")
def get_product(product_id):
    cache_key = f"product:{product_id}"
    product = cache.get(cache_key)

    if product is not None:
        return jsonify({"source": "cache", "data": product})

    product = PRODUCTS.get(product_id)
    if product is None:
        return jsonify({"error": "product_not_found"}), 404

    cache.put(cache_key, product, ttl=30)
    return jsonify({"source": "database", "data": product})


@app.get("/stats")
def stats():
    return jsonify({
        "cache": cache.get_stats(),
    })


@app.delete("/cache/<int:product_id>")
def delete_cached_product(product_id):
    deleted = cache.delete(f"product:{product_id}")
    return jsonify({"deleted": deleted})


if __name__ == "__main__":
    # Debug mode is disabled by default. Do not expose Flask's dev server
    # directly to the public internet for production deployments.
    app.run(host="127.0.0.1", port=5000, debug=False)
