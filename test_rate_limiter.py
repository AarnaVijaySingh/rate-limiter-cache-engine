from rate_limiter import RateLimiter


def test_allows_up_to_limit():
    limiter = RateLimiter(max_requests=2, window_seconds=60)
    assert limiter.is_allowed("alice") is True
    assert limiter.is_allowed("alice") is True
    assert limiter.is_allowed("alice") is False


def test_users_have_separate_limits():
    limiter = RateLimiter(max_requests=1, window_seconds=60)
    assert limiter.is_allowed("alice") is True
    assert limiter.is_allowed("bob") is True


def test_remaining_requests():
    limiter = RateLimiter(max_requests=3, window_seconds=60)
    assert limiter.get_remaining_requests("alice") == 3
    limiter.is_allowed("alice")
    assert limiter.get_remaining_requests("alice") == 2
