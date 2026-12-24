
def schedule_disk(requests, head, disk_size=200, algorithm="FCFS", direction="right"):
    """
    Simulate disk scheduling algorithms.

    Cylinders range from 0 to disk_size - 1.
    Returns service order, movement path, total movement,
    and a step-by-step movement table.
    """

    if disk_size <= 0:
        raise ValueError("Disk size must be greater than zero.")

    max_cylinder = disk_size - 1

    if not 0 <= head <= max_cylinder:
        raise ValueError(f"Initial head must be between 0 and {max_cylinder}.")

    if not requests:
        raise ValueError("Enter at least one disk request.")

    for request in requests:
        if not isinstance(request, int):
            raise ValueError("All disk requests must be integers.")
        if not 0 <= request <= max_cylinder:
            raise ValueError(
                f"Every request must be between 0 and {max_cylinder}."
            )

    algorithm = algorithm.upper()
    direction = direction.lower()

    if algorithm not in ["FCFS", "SSTF", "SCAN", "C-SCAN"]:
        raise ValueError("Unsupported disk scheduling algorithm.")

    if direction not in ["left", "right"]:
        raise ValueError("Direction must be left or right.")

    path = [head]
    service_order = []

    if algorithm == "FCFS":
        service_order = list(requests)
        path.extend(service_order)

    elif algorithm == "SSTF":
        remaining = list(enumerate(requests))
        current = head

        while remaining:
            # Stable tie-breaking: choose the earliest request entered.
            chosen = min(
                remaining,
                key=lambda item: (abs(item[1] - current), item[0])
            )

            request_index, request = chosen
            service_order.append(request)
            path.append(request)
            current = request
            remaining.remove(chosen)

    elif algorithm == "SCAN":
        left_requests = sorted(
            [r for r in requests if r < head], reverse=True
        )
        right_requests = sorted(
            [r for r in requests if r >= head]
        )

        if direction == "right":
            service_order = right_requests + left_requests
            path.extend(right_requests)

            # Reach the right edge before reversing.
            if path[-1] != max_cylinder:
                path.append(max_cylinder)

            path.extend(left_requests)

        else:
            service_order = left_requests + right_requests
            path.extend(left_requests)

            # Reach the left edge before reversing.
            if path[-1] != 0:
                path.append(0)

            path.extend(right_requests)

    elif algorithm == "C-SCAN":
        left_requests = [r for r in requests if r < head]
        right_requests = [r for r in requests if r >= head]

        if direction == "right":
            left_requests.sort()
            right_requests.sort()
            service_order = right_requests + left_requests
            path.extend(right_requests)

            # Move to the end, then wrap to cylinder zero.
            if path[-1] != max_cylinder:
                path.append(max_cylinder)

            path.append(0)
            path.extend(left_requests)

        else:
            left_requests.sort(reverse=True)
            right_requests.sort(reverse=True)
            service_order = left_requests + right_requests
            path.extend(left_requests)

            # Move to zero, then wrap to the final cylinder.
            if path[-1] != 0:
                path.append(0)

            path.append(max_cylinder)
            path.extend(right_requests)

    movement_table = []
    total_movement = 0

    for index in range(1, len(path)):
        start = path[index - 1]
        end = path[index]
        movement = abs(end - start)
        total_movement += movement

        movement_table.append({
            "Step": index,
            "From": start,
            "To": end,
            "Movement": movement
        })

    return {
        "algorithm": algorithm,
        "service_order": service_order,
        "path": path,
        "total_movement": total_movement,
        "movement_table": movement_table
    }
