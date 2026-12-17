"""Sample MPS driver memory, including cached allocations and Metal resources."""

import logging
from collections.abc import Iterator
from contextlib import contextmanager
from threading import Event, Thread


@contextmanager
def measure_mps() -> Iterator[None]:
    import torch

    if not torch.backends.mps.is_available():
        yield
        return
    stop = Event()
    peak = 0

    def sample() -> None:
        nonlocal peak
        while not stop.wait(0.01):
            peak = max(peak, torch.mps.driver_allocated_memory())

    thread = Thread(target=sample, daemon=True)
    thread.start()
    try:
        yield
        torch.mps.synchronize()
    finally:
        stop.set()
        thread.join()
        logging.getLogger(__name__).info(
            "Sampled peak MPS driver bytes: %d",
            max(peak, torch.mps.driver_allocated_memory()),
        )
