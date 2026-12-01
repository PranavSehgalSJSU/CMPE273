import queue
import threading
import time
from dataclasses import dataclass


@dataclass
class ReplicationEvent:
    seq: int
    stock: int


class Replica:
    def __init__(self, name: str, initial_stock: int = 10):
        self.name = name
        self._stock = initial_stock
        self._version = 0
        self._lock = threading.Lock()

    def write(self, new_stock: int, version: int) -> None:
        with self._lock:
            self._stock = new_stock
            self._version = version

    def read(self) -> tuple[int, int]:
        with self._lock:
            return self._stock, self._version


class ReplicationLink:
    def __init__(self, secondary: Replica, delay: float = 0.05):
        self.secondary = secondary
        self.delay = delay
        self._queue: queue.Queue[ReplicationEvent] = queue.Queue()
        self._active = threading.Event()
        self._active.set()
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def send(self, event: ReplicationEvent) -> None:
        self._queue.put(event)

    def pause(self) -> None:
        self._active.clear()

    def resume(self) -> None:
        self._active.set()

    def wait_caught_up(self, timeout: float = 2.0) -> None:
        deadline = time.time() + timeout
        while time.time() < deadline:
            if self._active.is_set() and self._queue.empty():
                time.sleep(self.delay * 1.5)
                return
            time.sleep(0.02)

    def stop(self) -> None:
        self._stop.set()
        self._active.set()
        self._thread.join(timeout=1.0)

    def _run(self) -> None:
        while not self._stop.is_set():
            try:
                event = self._queue.get(timeout=0.05)
            except queue.Empty:
                continue

            self._active.wait()
            if self._stop.is_set():
                break

            time.sleep(self.delay)
            self.secondary.write(event.stock, event.seq)
            self._queue.task_done()


class InventorySystem:
    def __init__(self, initial_stock: int = 10, delay: float = 0.05):
        self.primary = Replica("Primary", initial_stock)
        self.secondary = Replica("Secondary", initial_stock)
        self.link = ReplicationLink(self.secondary, delay)
        self._seq = 0

    def update_stock(self, new_stock: int) -> None:
        self._seq += 1
        self.primary.write(new_stock, self._seq)
        self.link.send(ReplicationEvent(seq=self._seq, stock=new_stock))

    def read_primary(self) -> tuple[int, int]:
        return self.primary.read()

    def read_secondary(self) -> tuple[int, int]:
        return self.secondary.read()


def main() -> None:
    system = InventorySystem(initial_stock=10, delay=0.05)

    try:

        print("Evidence of successful replication : ")
        system.update_stock(15)
        print("Primary immediately after write:", system.read_primary())
        system.link.wait_caught_up()
        print("Primary after replication:      ", system.read_primary())
        print("Secondary after replication:    ", system.read_secondary())

        system.update_stock(10)
        system.link.wait_caught_up()

        print("\nEvidence of the stale-read test.")
        system.link.pause()
        system.update_stock(9)
        print("Primary (latest):               ", system.read_primary())
        print("Secondary (stale read):         ", system.read_secondary())

        print("\nEvidence that replicas converge after replication resumes")
        system.link.resume()
        system.link.wait_caught_up()
        print("Primary after recovery:         ", system.read_primary())
        print("Secondary after recovery:       ", system.read_secondary())
    finally:
        system.link.stop()


if __name__ == "__main__":
    main()