# Rate Limiter + LRU Cache Engine

A small Python backend project demonstrating two common backend techniques:

- **Sliding-window rate limiting** using a hash map and queues.
- **LRU caching** using a hash map and a doubly linked list, with optional TTL expiration.

The Flask API uses an in-memory product dictionary to simulate a database.

## Features

- Per-user request limits (default: 5 requests per 60 seconds).
- LRU cache with configurable capacity.
- Optional cache TTL (time to live).
- Cache hit/miss statistics.
- Unit tests with pytest.

## Project structure

```text
rate-limiter-cache-engine/
├── main.py
├── rate_limiter.py
├── cache.py
├── requirements.txt
├── README.md
├── .gitignore
└── tests/
    ├── test_cache.py
    └── test_rate_limiter.py
```

## Requirements

- Python 3.10 or newer
- pip

## Run locally

```bash
python -m venv .venv
```

Activate the environment:

**macOS / Linux**
```bash
source .venv/bin/activate
```

**Windows**
```powershell
.venv\\Scripts\\activate
```

Install dependencies and start the server:

```bash
pip install -r requirements.txt
python main.py
```

The API runs at `http://127.0.0.1:5000`.

## API endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Health/info response |
| GET | `/products/1` | Get a product; first response comes from the simulated database, later responses from cache |
| GET | `/stats` | View cache statistics |
| DELETE | `/cache/1` | Remove product 1 from cache |

## Try it with curl

First request (cache miss):

```bash
curl http://127.0.0.1:5000/products/1
```

Second request (cache hit):

```bash
curl http://127.0.0.1:5000/products/1
```

Use a user ID to test rate limiting. The default limit is five requests per minute:

```bash
curl -H "X-User-ID: student1" http://127.0.0.1:5000/products/1
```

The sixth request from the same ID within the window receives HTTP `429`.

View cache statistics:

```bash
curl http://127.0.0.1:5000/stats
```

## Run tests

```bash
pytest -q
```

## DSA and complexity

### Sliding-window rate limiter

- Hash map: maps each user ID to a deque of request timestamps.
- Queue/deque: timestamps are stored in chronological order; expired timestamps are removed from the front.
- `is_allowed`: O(1) amortized per request because each timestamp is appended once and removed once.
- Space: O(U × R), where U is the number of active users and R is the maximum retained requests per user (plus any users that have not been cleaned up).

### LRU cache

- Hash map: locates a cache node in O(1) average time.
- Doubly linked list: moves recently used entries to the front and evicts from the back in O(1).
- `get`, `put`, and `delete`: O(1) average time, excluding expiration cleanup (expired entries are removed when accessed).
- Space: O(C), where C is cache capacity.

## Important production limitations

This is an educational, single-process implementation—not a production-ready distributed service.

- In-memory data is lost when the process restarts.
- Each server process has its own rate-limit and cache state. Multiple workers need shared storage such as Redis.
- The `X-User-ID` header is only for demonstration. A real service must derive identity from authenticated users; otherwise clients can choose arbitrary IDs.
- Flask's built-in development server is for local development. Use a production WSGI server and appropriate deployment security for a real deployment.
- Add authentication, monitoring, input validation, and load testing before production use.

## Possible next improvements

- Add a Redis-backed implementation for multiple server instances.
- Add a token-bucket rate limiter and compare it with the sliding-window approach.
- Add benchmarks and API integration tests.
- Add Docker support.
