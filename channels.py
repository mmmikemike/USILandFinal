
import threading
from typing import Any, Optional
from gc_heap import GCHeap

_CLOSED_SENTINEL = object()


class Channel:
    def __init__(self, capacity: int, heap: GCHeap) -> None:
        self.capacity = capacity
        self.heap = heap
        self.buffer = []
        self.closed = False

        # Shared lock and conditions for thread synchronization
        self.lock = threading.Lock()
        self.not_empty = threading.Condition(self.lock)
        self.not_full = threading.Condition(self.lock)

    def put(self, value: Any) -> None:
        with self.not_full:

            while len(self.buffer) >= self.capacity and not self.closed:
                self.not_full.wait()

            if self.closed:
                raise RuntimeError("Channel is closed")

            self.heap.incref(value)

            self.buffer.append(value)

            self.not_empty.notify()

    def get(self):
        with self.not_empty:

            # Wait while the buffer is empty and open
            while len(self.buffer) == 0 and not self.closed:
                self.not_empty.wait()

            # Return sentinel if closed and empty
            if len(self.buffer) == 0 and self.closed:
                return Channel.CLOSED

            # Remove the first value (FIFO)
            value = self.buffer.pop(0)

            self.not_full.notify()
            return value

    def close(self) -> None:
        with self.lock:

            self.closed = True

            self.not_empty.notify_all()
            self.not_full.notify_all()

    CLOSED = _CLOSED_SENTINEL


def producer_consumer_driver(
    heap: GCHeap,
    values: list,
    channel: Channel,
    num_consumers: int = 1
):
    delivered = []
    delivered_lock = threading.Lock()

    def produce():
        try:
            for v in values:

                # Allocate a value on the heap
                handle = heap.allocate(v)

                try:
                    channel.put(handle)
                finally:
                    # Release the creator reference
                    heap.decref(handle)
        finally:
            # Signal that production is finished
            channel.close()

    def consume():
        while True:
            handle = channel.get()

            if handle is Channel.CLOSED:
                return

            # Retrieve the actual value
            value = heap._objects[handle][0]

            # Safely record the delivered value
            with delivered_lock:
                delivered.append((handle, value))

            heap.decref(handle)

    # Create producer and consumer threads
    producer_thread = threading.Thread(target=produce)

    consumer_threads = [
        threading.Thread(target=consume)
        for _ in range(num_consumers)
    ]

    # Start all threads
    for t in [producer_thread] + consumer_threads:
        t.start()

    # Wait for all threads to finish
    producer_thread.join()

    for t in consumer_threads:
        t.join()

    return delivered
