"""Threaded Node Simulation.

Simulates a single node in a distributed system running two concurrent
tasks (a counter updater and a heartbeat sender) that share data
protected by one threading.Lock.
"""

import threading
import time

ITERATIONS = 5

counter = 0
heartbeats_sent = 0
events = []
lock = threading.Lock()


def counter_task():
    global counter
    for _ in range(ITERATIONS):
        time.sleep(0.2)  # delay outside the lock so threads can interleave
        with lock:
            counter += 1
            events.append(f"[counter] updated to {counter}")


def heartbeat_task():
    global heartbeats_sent
    for _ in range(ITERATIONS):
        time.sleep(0.3)
        with lock:
            heartbeats_sent += 1
            events.append(f"[heartbeat] #{heartbeats_sent} sent")


def main():
    t1 = threading.Thread(target=counter_task, name="CounterThread")
    t2 = threading.Thread(target=heartbeat_task, name="HeartbeatThread")

    t1.start()
    t2.start()

    t1.join()
    t2.join()

    # Both threads are done, but we still read under the lock for consistency.
    with lock:
        print("=== Events log ===")
        for event in events:
            print(event)
        print("=== Summary ===")
        print(f"counter = {counter}")
        print(f"heartbeats_sent = {heartbeats_sent}")
        print(f"total events = {len(events)}")


if __name__ == "__main__":
    main()
