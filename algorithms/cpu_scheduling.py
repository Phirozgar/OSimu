from collections import deque


def validate_processes(processes):
    if not isinstance(processes, list) or not processes:
        raise ValueError("At least one process is required.")

    seen = set()
    normalized = []
    for index, process in enumerate(processes):
        pid = str(process.get("id", "")).strip()
        if not pid:
            raise ValueError("Every process needs an ID.")
        if pid in seen:
            raise ValueError("Process IDs must be unique.")
        seen.add(pid)

        arrival = process.get("arrival_time")
        burst = process.get("burst_time")
        if isinstance(arrival, bool) or not isinstance(arrival, int) or arrival < 0:
            raise ValueError("Arrival times must be non-negative integers.")
        if isinstance(burst, bool) or not isinstance(burst, int) or burst <= 0:
            raise ValueError("Burst times must be positive integers.")
        normalized.append({"id": pid, "arrival_time": arrival, "burst_time": burst, "_index": index})
    return normalized


def _initial_state(processes, ready_queue=None):
    return {
        "time": 0,
        "running_process": None,
        "ready_queue": list(ready_queue or []),
        "remaining_times": {p["id"]: p["burst_time"] for p in processes},
        "completed": [],
    }


def _metrics(processes, current_time, first_start, completion):
    rows = []
    for process in processes:
        pid = process["id"]
        ct = completion[pid]
        tat = ct - process["arrival_time"]
        wt = tat - process["burst_time"]
        rt = first_start[pid] - process["arrival_time"]
        rows.append({
            "id": pid,
            "arrival_time": process["arrival_time"],
            "burst_time": process["burst_time"],
            "completion_time": ct,
            "turnaround_time": tat,
            "waiting_time": wt,
            "response_time": rt,
        })
    count = len(rows)
    return {
        "process_metrics": rows,
        "averages": {
            "average_waiting_time": round(sum(r["waiting_time"] for r in rows) / count, 2),
            "average_turnaround_time": round(sum(r["turnaround_time"] for r in rows) / count, 2),
        },
    }


def fcfs(processes):
    processes = validate_processes(processes)
    ordered = sorted(processes, key=lambda p: (p["arrival_time"], p["_index"]))
    time = 0
    gantt = []
    first_start = {}
    completion = {}
    events = [{
        "step": 0,
        "time": 0,
        "action": "INITIAL",
        "process": None,
        "state": _initial_state(processes),
        "explanation": "Initial state: no process is running.",
    }]

    for process in ordered:
        pid = process["id"]
        if time < process["arrival_time"]:
            gantt.append({"process": "IDLE", "start": time, "end": process["arrival_time"]})
            events.append({
                "step": len(events),
                "time": time,
                "action": "CPU_IDLE",
                "process": "IDLE",
                "state": {
                    "time": time,
                    "running_process": "IDLE",
                    "ready_queue": [],
                    "remaining_times": {p["id"]: p["burst_time"] for p in processes},
                    "completed": list(completion),
                },
                "explanation": f"The CPU is idle until {pid} arrives at time {process['arrival_time']}.",
            })
            time = process["arrival_time"]

        first_start[pid] = time
        ready = [p["id"] for p in ordered if p["arrival_time"] <= time and p["id"] not in completion and p["id"] != pid]
        end = time + process["burst_time"]
        gantt.append({"process": pid, "start": time, "end": end})
        state_remaining = {p["id"]: p["burst_time"] for p in processes}
        state_remaining[pid] = 0
        events.append({
            "step": len(events),
            "time": time,
            "action": "PROCESS_STARTED",
            "process": pid,
            "state": {
                "time": time,
                "running_process": pid,
                "ready_queue": ready,
                "remaining_times": state_remaining,
                "completed": list(completion),
            },
            "explanation": f"{pid} arrived first and starts non-preemptively at time {time}; it runs until time {end}.",
        })
        time = end
        completion[pid] = time

        state_remaining[pid] = 0
        events.append({
            "step": len(events),
            "time": time,
            "action": "PROCESS_COMPLETED",
            "process": pid,
            "state": {
                "time": time,
                "running_process": None,
                "ready_queue": [p["id"] for p in ordered if p["arrival_time"] <= time and p["id"] not in completion],
                "remaining_times": state_remaining,
                "completed": list(completion),
            },
            "explanation": f"{pid} finishes at time {time}.",
        })

    result = _metrics(processes, time, first_start, completion)
    return {"events": events, "gantt_chart": gantt, **result,
            "assumptions": ["Single CPU", "Non-preemptive FCFS", "No context-switch overhead", "Integer time units"]}


def sjf(processes):
    processes = validate_processes(processes)
    time = 0
    unfinished = list(processes)
    gantt = []
    first_start = {}
    completion = {}
    events = [{
        "step": 0, "time": 0, "action": "INITIAL", "process": None,
        "state": _initial_state(processes),
        "explanation": "Initial state: no process is running.",
    }]

    while unfinished:
        ready = [p for p in unfinished if p["arrival_time"] <= time]
        if not ready:
            next_time = min(p["arrival_time"] for p in unfinished)
            gantt.append({"process": "IDLE", "start": time, "end": next_time})
            events.append({
                "step": len(events), "time": time, "action": "CPU_IDLE", "process": "IDLE",
                "state": {"time": time, "running_process": "IDLE", "ready_queue": [], "remaining_times": {p["id"]: p["burst_time"] for p in processes}, "completed": list(completion)},
                "explanation": f"No process is ready. The CPU waits until time {next_time}.",
            })
            time = next_time
            ready = [p for p in unfinished if p["arrival_time"] <= time]

        process = min(ready, key=lambda p: (p["burst_time"], p["arrival_time"], p["_index"]))
        pid = process["id"]
        first_start[pid] = time
        ready_ids = [p["id"] for p in ready if p["id"] != pid]
        end = time + process["burst_time"]
        gantt.append({"process": pid, "start": time, "end": end})
        remaining = {p["id"]: p["burst_time"] for p in processes}
        remaining[pid] = 0
        events.append({
            "step": len(events), "time": time, "action": "PROCESS_STARTED", "process": pid,
            "state": {"time": time, "running_process": pid, "ready_queue": ready_ids, "remaining_times": remaining, "completed": list(completion)},
            "explanation": f"{pid} has the shortest burst ({process['burst_time']}) among arrived processes and runs non-preemptively.",
        })
        time = end
        completion[pid] = time
        unfinished.remove(process)
        remaining[pid] = 0
        events.append({
            "step": len(events), "time": time, "action": "PROCESS_COMPLETED", "process": pid,
            "state": {"time": time, "running_process": None, "ready_queue": [p["id"] for p in unfinished if p["arrival_time"] <= time], "remaining_times": remaining, "completed": list(completion)},
            "explanation": f"{pid} finishes at time {time}.",
        })

    result = _metrics(processes, time, first_start, completion)
    return {"events": events, "gantt_chart": gantt, **result,
            "assumptions": ["Single CPU", "Non-preemptive SJF", "No context-switch overhead", "Integer time units"]}


def round_robin(processes, quantum):
    processes = validate_processes(processes)
    if isinstance(quantum, bool) or not isinstance(quantum, int) or quantum <= 0:
        raise ValueError("Time quantum must be a positive integer.")

    ordered = sorted(processes, key=lambda p: (p["arrival_time"], p["_index"]))
    remaining = {p["id"]: p["burst_time"] for p in processes}
    time = 0
    queue = deque()
    not_arrived = {p["arrival_time"]: [] for p in ordered}
    for p in ordered:
        not_arrived.setdefault(p["arrival_time"], []).append(p)
    arrivals = sorted({p["arrival_time"] for p in ordered})
    arrival_index = 0
    gantt = []
    first_start = {}
    completion = {}
    completed_ids = []
    events = [{
        "step": 0, "time": 0, "action": "INITIAL", "process": None,
        "state": _initial_state(processes),
        "explanation": "Initial state: the ready queue is empty.",
    }]

    while arrival_index < len(arrivals) or queue:
        while arrival_index < len(arrivals) and arrivals[arrival_index] <= time:
            for process in not_arrived[arrivals[arrival_index]]:
                queue.append(process)
            arrival_index += 1

        if not queue:
            next_time = arrivals[arrival_index] if arrival_index < len(arrivals) else time
            if next_time > time:
                gantt.append({"process": "IDLE", "start": time, "end": next_time})
                events.append({
                    "step": len(events), "time": time, "action": "CPU_IDLE", "process": "IDLE",
                    "state": {"time": time, "running_process": "IDLE", "ready_queue": [], "remaining_times": remaining, "completed": completed_ids},
                    "explanation": f"No process is ready. The CPU is idle until time {next_time}.",
                })
                time = next_time
            continue

        process = queue.popleft()
        pid = process["id"]
        if pid not in first_start:
            first_start[pid] = time
        run = min(quantum, remaining[pid])
        start = time
        end = time + run
        remaining[pid] -= run
        gantt.append({"process": pid, "start": start, "end": end})

        events.append({
            "step": len(events), "time": start, "action": "PROCESS_STARTED", "process": pid,
            "state": {"time": start, "running_process": pid, "ready_queue": [p["id"] for p in queue], "remaining_times": dict(remaining), "completed": completed_ids},
            "explanation": f"{pid} runs from time {start} to {end} for up to one quantum of {quantum}.",
        })
        time = end

        # Add arrivals through time t, then requeue a still-running process.
        while arrival_index < len(arrivals) and arrivals[arrival_index] <= time:
            for arrived in not_arrived[arrivals[arrival_index]]:
                queue.append(arrived)
            arrival_index += 1

        if remaining[pid] > 0:
            queue.append(process)
            events.append({
                "step": len(events), "time": time, "action": "QUANTUM_EXPIRED", "process": pid,
                "state": {"time": time, "running_process": None, "ready_queue": [p["id"] for p in queue], "remaining_times": dict(remaining), "completed": completed_ids},
                "explanation": f"{pid}'s quantum expires with {remaining[pid]} burst units left, so it moves to the back of the ready queue.",
            })
        else:
            completion[pid] = time
            completed_ids.append(pid)
            events.append({
                "step": len(events), "time": time, "action": "PROCESS_COMPLETED", "process": pid,
                "state": {"time": time, "running_process": None, "ready_queue": [p["id"] for p in queue], "remaining_times": dict(remaining), "completed": completed_ids},
                "explanation": f"{pid} finishes at time {time}.",
            })

    result = _metrics(processes, time, first_start, completion)
    return {"events": events, "gantt_chart": gantt, **result,
            "assumptions": ["Single CPU", "Round Robin with no context-switch overhead", "New arrivals are enqueued before requeueing the running process", "Integer time units"]}


def schedule(algorithm, processes, quantum=None):
    name = str(algorithm).lower()
    if name == "fcfs":
        return fcfs(processes)
    if name in ("sjf", "non_preemptive_sjf"):
        return sjf(processes)
    if name in ("round_robin", "rr"):
        return round_robin(processes, quantum)
    raise ValueError("Algorithm must be fcfs, sjf, or round_robin.")
