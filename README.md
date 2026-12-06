# Threaded Node Simulation

Distributed Systems - Assignment 1. A single node runs two concurrent
threads (counter + heartbeat) that share data protected by a `threading.Lock`.

## Run

    python node_simulation.py

(on Windows with the Python launcher: `py node_simulation.py`)

## What the assignment asks, and where it is in the code

| Requirement | Where |
|---|---|
| Counter thread: increments `counter`, appends an update message to `events` after `time.sleep` | `counter_task` |
| Heartbeat thread: increments `heartbeats_sent`, appends a heartbeat message to the same `events` after `time.sleep` | `heartbeat_task` |
| `threading.Lock` around every read/write of `counter`, `heartbeats_sent`, `events` | `with lock:` in both tasks and in the final print |
| `join()` both threads, then print the events log | `main` |

## Key ideas

- **Thread**: a separate flow of execution in the same program; threads share memory.
- **Race condition**: two threads read the same value, both change it, and one update is lost.
- **Lock**: only one thread can hold it, so the code inside `with lock:` runs one thread at a time.
- **sleep outside the lock**: keeps the lock short so the threads still overlap.
- **join()**: the main thread waits, so the log is printed only when both threads are done.
- **Heartbeat**: a node periodically says "I am alive" so other nodes can detect failures.
