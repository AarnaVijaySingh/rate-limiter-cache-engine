"""Thread-safe in-memory LRU cache with optional TTL."""
import time
from threading import Lock


class _Node:
    def __init__(self, key=None, value=None, expires_at=None):
        self.key = key
        self.value = value
        self.expires_at = expires_at
        self.prev = None
        self.next = None


class LRUCache:
    def __init__(self, capacity: int = 5):
        if capacity <= 0:
            raise ValueError("capacity must be positive")

        self.capacity = capacity
        self._items = {}
        self._head = _Node()
        self._tail = _Node()
        self._head.next = self._tail
        self._tail.prev = self._head
        self._lock = Lock()
        self.hits = 0
        self.misses = 0

    def _unlink(self, node):
        node.prev.next = node.next
        node.next.prev = node.prev

    def _add_to_front(self, node):
        node.next = self._head.next
        node.prev = self._head
        self._head.next.prev = node
        self._head.next = node

    def _move_to_front(self, node):
        self._unlink(node)
        self._add_to_front(node)

    def get(self, key):
        with self._lock:
            node = self._items.get(key)

            if node is None:
                self.misses += 1
                return None

            if node.expires_at is not None and time.monotonic() >= node.expires_at:
                self._unlink(node)
                del self._items[key]
                self.misses += 1
                return None

            self._move_to_front(node)
            self.hits += 1
            return node.value

    def put(self, key, value, ttl=None):
        if ttl is not None and ttl <= 0:
            self.delete(key)
            return

        expires_at = time.monotonic() + ttl if ttl is not None else None

        with self._lock:
            existing = self._items.get(key)

            if existing is not None:
                existing.value = value
                existing.expires_at = expires_at
                self._move_to_front(existing)
                return

            if len(self._items) >= self.capacity:
                least_recent = self._tail.prev
                self._unlink(least_recent)
                del self._items[least_recent.key]

            node = _Node(key, value, expires_at)
            self._add_to_front(node)
            self._items[key] = node

    def delete(self, key):
        with self._lock:
            node = self._items.get(key)
            if node is None:
                return False

            self._unlink(node)
            del self._items[key]
            return True

    def get_stats(self):
        with self._lock:
            return {
                "capacity": self.capacity,
                "items": len(self._items),
                "hits": self.hits,
                "misses": self.misses,
            }
