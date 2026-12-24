
from collections import deque


def schedule_cpu(processes, algorithm, quantum=2):
    """
    Simulates CPU scheduling algorithms.

    Each process:
    PID, Arrival, Burst, Priority

    Lower priority number = higher priority.
    """

    if not processes:
        raise ValueError("Please add at least one process.")

    jobs = []
    for index, p in enumerate(processes):
        arrival = int(p["Arrival"])
        burst = int(p["Burst"])
        priority = int(p["Priority"])

        if arrival < 0 or burst <= 0 or priority < 0:
            raise ValueError(
                "Arrival and priority must be non-negative, "
                "and burst time must be positive."
            )

        jobs.append({
            "PID": str(p["PID"]),
            "Arrival": arrival,
            "Burst": burst,
            "Priority": priority,
            "order": index
        })

    if len({p["PID"] for p in jobs}) != len(jobs):
        raise ValueError("Process IDs must be unique.")

    jobs.sort(key=lambda p: (p["Arrival"], p["order"]))

    remaining = {p["PID"]: p["Burst"] for p in jobs}
    completion = {}
    segments = []
    time = 0

    def add_segment(pid, start, end):
        if end > start:
            segments.append({
                "Process": pid,
                "Start": start,
                "End": end
            })

    # FCFS
    if algorithm == "FCFS":
        for p in jobs:
            if time < p["Arrival"]:
                add_segment("IDLE", time, p["Arrival"])
                time = p["Arrival"]

            start = time
            time += p["Burst"]

            add_segment(p["PID"], start, time)
            completion[p["PID"]] = time

    # SJF and Priority (Non-preemptive)
    elif algorithm in ["SJF", "Priority"]:
        pending = jobs.copy()

        while pending:
            available = [
                p for p in pending
                if p["Arrival"] <= time
            ]

            if not available:
                next_arrival = min(
                    p["Arrival"] for p in pending
                )
                add_segment("IDLE", time, next_arrival)
                time = next_arrival
                continue

            if algorithm == "SJF":
                selected = min(
                    available,
                    key=lambda p: (
                        p["Burst"], p["Arrival"], p["order"]
                    )
                )
            else:
                selected = min(
                    available,
                    key=lambda p: (
                        p["Priority"], p["Arrival"], p["order"]
                    )
                )

            pending.remove(selected)

            start = time
            time += selected["Burst"]

            add_segment(selected["PID"], start, time)
            completion[selected["PID"]] = time

    # Round Robin
    elif algorithm == "Round Robin":
        if quantum <= 0:
            raise ValueError("Time quantum must be positive.")

        ready = deque()
        index = 0
        time = 0

        while len(completion) < len(jobs):

            # Add newly arrived processes
            while (
                index < len(jobs)
                and jobs[index]["Arrival"] <= time
            ):
                ready.append(jobs[index])
                index += 1

            if not ready:
                next_arrival = jobs[index]["Arrival"]
                add_segment("IDLE", time, next_arrival)
                time = next_arrival
                continue

            current = ready.popleft()
            pid = current["PID"]

            start = time
            execution = min(quantum, remaining[pid])
            time += execution
            remaining[pid] -= execution

            add_segment(pid, start, time)

            # Processes arriving during execution join the queue
            while (
                index < len(jobs)
                and jobs[index]["Arrival"] <= time
            ):
                ready.append(jobs[index])
                index += 1

            if remaining[pid] > 0:
                ready.append(current)
            else:
                completion[pid] = time

    else:
        raise ValueError("Unknown scheduling algorithm.")

    # Calculate performance metrics
    results = []

    for p in jobs:
        pid = p["PID"]
        ct = completion[pid]
        tat = ct - p["Arrival"]
        wt = tat - p["Burst"]

        results.append({
            "Process": pid,
            "Arrival Time": p["Arrival"],
            "Burst Time": p["Burst"],
            "Priority": p["Priority"],
            "Completion Time": ct,
            "Turnaround Time": tat,
            "Waiting Time": wt
        })

    average_wt = sum(
        r["Waiting Time"] for r in results
    ) / len(results)

    average_tat = sum(
        r["Turnaround Time"] for r in results
    ) / len(results)

    return {
        "results": results,
        "segments": segments,
        "average_wt": average_wt,
        "average_tat": average_tat
    }
