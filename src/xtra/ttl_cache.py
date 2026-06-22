import time
from functools import wraps, lru_cache


def ttl_cache(ttl_in_seconds, max_size=300):
    def decorator(func):
        @lru_cache(maxsize=max_size)
        @wraps(func)
        def wrapped_func(*args, ttl_hash=None, **kwargs):
            del ttl_hash
            return func(*args, **kwargs)

        def get_ttl_hash():
            return (
                int(time.time() / ttl_in_seconds) if ttl_in_seconds > 0 else time.time()
            )

        def wrapper(*args, **kwargs):
            return wrapped_func(*args, ttl_hash=get_ttl_hash(), **kwargs)

        wrapper.cache_clear = wrapped_func.cache_clear
        wrapper.__wrapped__ = wrapped_func
        return wrapper

    return decorator
