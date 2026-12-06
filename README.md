# Threaded Node Simulation

Assignment 1: simulate a single node in a distributed system with two
concurrent threads (counter + heartbeat) sharing data protected by a
`threading.Lock`.

## Run

    python node_simulation.py

## How it works

- `counter_task`: increments `counter` and logs an update message.
- `heartbeat_task`: increments `heartbeats_sent` and logs a heartbeat message.
- Every read/write of `counter`, `heartbeats_sent` and `events` happens inside `with lock:`.
- `time.sleep` is called outside the lock so the threads actually interleave.
- `main` uses `join()` on both threads, then prints the events log.
