def validate_bankers(available, allocation, maximum):
    if not isinstance(available, list) or not available:
        raise ValueError("Available resources must be a non-empty vector.")
    if any(isinstance(v, bool) or not isinstance(v, int) or v < 0 for v in available):
        raise ValueError("Available resources must be non-negative integers.")

    resource_count = len(available)
    if not isinstance(allocation, list) or not allocation:
        raise ValueError("Allocation matrix must contain at least one process.")
    if not isinstance(maximum, list) or len(maximum) != len(allocation):
        raise ValueError("Maximum matrix must have the same number of rows as the allocation matrix.")

    for matrix_name, matrix in (("Allocation", allocation), ("Maximum", maximum)):
        if len(matrix) != len(allocation):
            raise ValueError(f"{matrix_name} matrix has an invalid number of rows.")
        for row in matrix:
            if not isinstance(row, list) or len(row) != resource_count:
                raise ValueError(f"Every {matrix_name.lower()} row must match the resource count.")
            if any(isinstance(v, bool) or not isinstance(v, int) or v < 0 for v in row):
                raise ValueError(f"{matrix_name} values must be non-negative integers.")
    for i in range(len(allocation)):
        for j in range(resource_count):
            if allocation[i][j] > maximum[i][j]:
                raise ValueError("Allocation cannot exceed Maximum for any resource.")


def bankers_safety(available, allocation, maximum):
    validate_bankers(available, allocation, maximum)
    process_count = len(allocation)
    resource_count = len(available)
    need = [[maximum[i][j] - allocation[i][j] for j in range(resource_count)] for i in range(process_count)]
    work = list(available)
    finish = [False] * process_count
    safe_sequence = []
    events = [{
        "step": 0,
        "time": 0,
        "action": "INITIAL",
        "process": None,
        "work": work,
        "candidate_need": None,
        "can_finish": None,
        "finish": list(finish),
        "explanation": "Initial state: Work equals Available and no process is finished.",
    }]

    while len(safe_sequence) < process_count:
        selected = None
        for i in range(process_count):
            if finish[i]:
                continue
            can_finish = all(need[i][j] <= work[j] for j in range(resource_count))
            events.append({
                "step": len(events),
                "time": len(events),
                "action": "CANDIDATE_CHECK",
                "process": f"P{i}",
                "work": list(work),
                "candidate_need": need[i],
                "can_finish": can_finish,
                "finish": list(finish),
                "explanation": (
                    f"P{i}'s Need {need[i]} can be satisfied by Work {work}, so P{i} is eligible."
                    if can_finish else
                    f"P{i}'s Need {need[i]} cannot be satisfied by Work {work}, so P{i} waits."
                ),
            })
            if can_finish:
                selected = i
                break

        if selected is None:
            break

        finish[selected] = True
        safe_sequence.append(f"P{selected}")
        work = [work[j] + allocation[selected][j] for j in range(resource_count)]
        events.append({
            "step": len(events),
            "time": len(events),
            "action": "PROCESS_COMPLETED",
            "process": f"P{selected}",
            "work": list(work),
            "candidate_need": need[selected],
            "can_finish": True,
            "finish": list(finish),
            "explanation": f"P{selected} is selected and finished; its allocation is released, updating Work to {work}.",
        })

    is_safe = all(finish)
    if not is_safe:
        events.append({
            "step": len(events),
            "time": len(events),
            "action": "NO_SAFE_SEQUENCE",
            "process": None,
            "work": list(work),
            "candidate_need": None,
            "can_finish": False,
            "finish": list(finish),
            "explanation": "No remaining process can finish with the current Work, so no safe sequence is found.",
        })

    return {
        "need": need,
        "events": events,
        "is_safe": is_safe,
        "safe_sequence": safe_sequence if is_safe else [],
        "assumptions": [
            "Banker's safety algorithm only; it does not handle a separate resource request",
            "The unsafe state means safety cannot be established, not necessarily that deadlock exists",
        ],
    }
