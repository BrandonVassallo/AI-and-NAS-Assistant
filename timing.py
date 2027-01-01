"""Measure how long each stage of a reply takes."""
import time
from contextlib import contextmanager

from style import debug


@contextmanager
def timed(label):
    """Print how long the code inside a 'with' block took.

    The time is printed even if the block fails or is cancelled.

    Args:
        label: Name of the stage being measured.
    """
    start = time.perf_counter()
    try:
        yield
    finally:
        debug(f"  [time] {label}: {time.perf_counter() - start:.1f}s")