
import threading
from typing import Any, List


class HeapNode:
    def __init__(self, **fields: Any) -> None:
        self.fields = fields

    def get_child_handles(self) -> List[int]:
        return [
            v for v in self.fields.values()
            if isinstance(v, int)
        ]


class GCHeap:
    def __init__(self) -> None:
        self.heap = {}
        self._objects = self.heap
        self.next_handle = 1

        # Protect the heap from concurrent access
        self.lock = threading.RLock()

    def allocate(self, obj: Any) -> int:
        with self.lock:
            # Generate a unique handle
            handle = self.next_handle
            self.next_handle += 1

            # Store object with an initial reference count of 1
            self.heap[handle] = [obj, 1]

            return handle

    def incref(self, handle: int) -> None:
        with self.lock:
            # Increase reference count
            if handle in self.heap:
                self.heap[handle][1] += 1

    def decref(self, handle: int) -> None:
        with self.lock:
            # Ignore handles that do not exist
            if handle not in self.heap:
                return

            # Decrease reference count
            self.heap[handle][1] -= 1

            # Delete object when no references remain
            if self.heap[handle][1] == 0:
                obj = self.heap[handle][0]
                del self.heap[handle]

                # Release references to child objects
                if hasattr(obj, "get_child_handles"):
                    for child in obj.get_child_handles():
                        self.decref(child)

    def is_alive(self, handle: int) -> bool:
        with self.lock:
            return handle in self.heap

    def live_count(self) -> int:
        with self.lock:
            return len(self.heap)
