import time

from cache import LRUCache


def test_put_and_get():
    cache = LRUCache(capacity=2)
    cache.put("a", 1)
    assert cache.get("a") == 1


def test_lru_item_is_evicted():
    cache = LRUCache(capacity=2)
    cache.put("a", 1)
    cache.put("b", 2)
    cache.get("a")  # a becomes most recently used
    cache.put("c", 3)  # b should be evicted
    assert cache.get("a") == 1
    assert cache.get("b") is None
    assert cache.get("c") == 3


def test_ttl_expiration():
    cache = LRUCache(capacity=2)
    cache.put("short", "lives briefly", ttl=0.01)
    time.sleep(0.03)
    assert cache.get("short") is None


def test_delete():
    cache = LRUCache(capacity=2)
    cache.put("a", 1)
    assert cache.delete("a") is True
    assert cache.delete("a") is False
