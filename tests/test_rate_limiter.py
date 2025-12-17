from warp_assessment.http_client import TokenBucketRateLimiter


def test_rate_limiter_acquire_does_not_go_negative():
    t = 0.0

    def clock():
        return t

    rl = TokenBucketRateLimiter(10.0, burst=1, clock=clock)

    # First acquire consumes the initial burst token.
    rl.acquire()

    # Advance time enough to refill.
    t += 0.2
    rl.acquire()
