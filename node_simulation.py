"""Threaded Node Simulation (Distributed Systems, Assignment 1).

One node runs two concurrent threads:
  * CounterThread   - increments a shared counter and logs an update.
  * HeartbeatThread - increments a shared heartbeat counter and logs a heartbeat.
All shared data (counter, heartbeats_sent, events) is read and written only
while holding the node's threading.Lock.

Usage:
    python node_simulation.py              # normal run (with lock)
    python node_simulation.py --no-lock    # race-condition demo (NO lock, for explanation only)
"""

import argparse
import contextlib
import threading
import time

BANNER = """\
================================================================
 Threaded Node Simulation
 - One node, two threads running at the same time:
     CounterThread   : counter += 1, then logs an update
     HeartbeatThread : heartbeats_sent += 1, then logs a heartbeat
 - Both threads write to the SAME shared state (counter,
   heartbeats_sent, events). Without protection, two threads
   can read the same value and overwrite each other's update
   (a race condition). A threading.Lock lets only one thread
   touch the shared state at a time.
 - sleep() is done OUTSIDE the lock, so threads still overlap.
 - The main thread join()s both threads, then prints the log.
================================================================"""


class Node:
    """A single node with shared state protected by one lock."""

    def __init__(self, node_id, use_lock=True):
        self.node_id = node_id
        # Shared state (always accessed under self.lock when use_lock=True)
        self.counter = 0
        self.heartbeats_sent = 0
        self.events = []
        self.next_seq = 1
        self.lock = threading.Lock() if use_lock else contextlib.nullcontext()
        self.start_time = time.monotonic()

    def _log(self, thread_name, message):
        """Append one numbered event. Caller must hold the lock."""
        seq = self.next_seq
        time.sleep(0)  # yield the CPU: harmless with the lock, exposes the race without it
        self.next_seq = seq + 1
        elapsed = time.monotonic() - self.start_time
        self.events.append((seq, elapsed, thread_name, message))

    def counter_task(self, iterations, delay):
        for _ in range(iterations):
            time.sleep(delay)  # outside the lock
            with self.lock:
                self.counter += 1
                self._log("CounterThread", f"counter -> {self.counter}")

    def heartbeat_task(self, iterations, delay):
        for _ in range(iterations):
            time.sleep(delay)  # outside the lock
            with self.lock:
                self.heartbeats_sent += 1
                self._log("HeartbeatThread", f"heartbeat #{self.heartbeats_sent} sent from {self.node_id}")

    def run(self, iterations, counter_delay, heartbeat_delay):
        t1 = threading.Thread(target=self.counter_task, args=(iterations, counter_delay), name="CounterThread")
        t2 = threading.Thread(target=self.heartbeat_task, args=(iterations, heartbeat_delay), name="HeartbeatThread")
        t1.start()
        t2.start()
        t1.join()  # main thread waits for both threads
        t2.join()


def main():
    parser = argparse.ArgumentParser(description="Threaded node simulation")
    parser.add_argument("--no-lock", action="store_true",
                        help="demo only: run WITHOUT the lock to show the race condition")
    args = parser.parse_args()

    print(BANNER)

    if args.no_lock:
        node = Node("node-1", use_lock=False)
        node.run(iterations=300, counter_delay=0.001, heartbeat_delay=0.001)
        expected = 600
        unique = len({e[0] for e in node.events})
        print("\n[DEMO] NO lock used")
        print(f"events logged        : {len(node.events)} (expected {expected})")
        print(f"unique sequence nums : {unique} (should equal events logged)")
        print(f"duplicate sequence # : {len(node.events) - unique}")
        print("Duplicates mean two threads read the same next_seq: a race condition.")
        return

    node = Node("node-1", use_lock=True)
    node.run(iterations=5, counter_delay=0.2, heartbeat_delay=0.3)

    with node.lock:
        print("\n=== Events log ===")
        for seq, elapsed, thread_name, message in node.events:
            print(f"#{seq:<3} t={elapsed:5.2f}s  [{thread_name}] {message}")
        print("\n=== Summary ===")
        print(f"counter         = {node.counter}")
        print(f"heartbeats_sent = {node.heartbeats_sent}")
        print(f"total events    = {len(node.events)}")


if __name__ == "__main__":
    main()
