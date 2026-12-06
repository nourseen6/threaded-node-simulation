# Threaded Node Simulation

Distributed Systems - Assignment 1. A single node runs two concurrent
threads (counter + heartbeat) that share data protected by a `threading.Lock`.

## Run

    python node_simulation.py            # normal run, with lock
    python node_simulation.py --no-lock  # demo only: shows the race condition

## What the assignment asks, and where it is in the code

| Requirement | Where |
|---|---|
| Counter thread: increments `counter`, appends a message to `events` after `time.sleep` | `Node.counter_task` |
| Heartbeat thread: increments `heartbeats_sent`, appends a message to the same `events` after `time.sleep` | `Node.heartbeat_task` |
| `threading.Lock` around every read/write of `counter`, `heartbeats_sent`, `events` | `with self.lock:` blocks, and the final print |
| `join()` both threads, then print the events log | `Node.run` and `main` |

## What we understood

- **Thread**: a separate flow of execution inside the same program. Both threads share the same memory, so they see the same `counter` and `events`.
- **Race condition**: two threads read the same value, both modify it, and one update is lost. Here it shows up as duplicate sequence numbers when the lock is removed (`--no-lock`).
- **Lock**: only one thread can hold it at a time, so the read-modify-write on shared data happens as one unit.
- **sleep outside the lock**: the lock should be held for as short a time as possible. Sleeping inside it would force the threads to run one after another.
- **join()**: makes the main thread wait. Without it, the main thread could print the log before the threads finish.
- **Why heartbeats**: in distributed systems, a node periodically says "I'm alive" so other nodes can detect failures.

## Extras beyond the requirement

- `Node` class keeps all shared state and the lock together.
- Each event has a sequence number and a timestamp (assigned under the lock).
- `--no-lock` is a teaching demo only; the normal run always uses the lock.
