import logging
import time
from functools import wraps


def time_function(func):
    @wraps(func)
    async def wrapper(*args, **kwargs):
        start_time = time.time()
        result = await func(*args, **kwargs)
        end_time = time.time()
        duration = end_time - start_time
        logging.info(
            f"\n\nFunction {func.__name__} took {duration:.4f} seconds to run\n\n")
        return result
    return wrapper
