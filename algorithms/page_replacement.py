from collections import deque


def validate_references(references, frame_count):
    if not isinstance(references, list) or not references:
        raise ValueError("Reference string must contain at least one page.")
    if any(isinstance(page, bool) or not isinstance(page, int) or page < 0 for page in references):
        raise ValueError("Page references must be non-negative integers.")
    if isinstance(frame_count, bool) or not isinstance(frame_count, int) or frame_count <= 0:
        raise ValueError("Frame count must be a positive integer.")


def page_replacement(references, frame_count, algorithm):
    validate_references(references, frame_count)
    name = str(algorithm).lower()
    if name not in ("fifo", "lru"):
        raise ValueError("Algorithm must be fifo or lru.")

    frames = []
    fifo_queue = deque()
    last_used = {}
    hits = 0
    faults = 0
    events = [{
        "step": 0,
        "time": 0,
        "action": "INITIAL",
        "page": None,
        "frames": [None] * frame_count,
        "evicted_page": None,
        "result": "INITIAL",
        "explanation": "Initial state: all memory frames are empty.",
    }]

    for index, page in enumerate(references, start=1):
        evicted = None
        if page in frames:
            result = "HIT"
            hits += 1
            if name == "lru":
                last_used[page] = index
            explanation = f"Page {page} is already in memory, so this is a hit."
        else:
            result = "FAULT"
            faults += 1
            if len(frames) < frame_count:
                frames.append(page)
                if name == "fifo":
                    fifo_queue.append(page)
            else:
                if name == "fifo":
                    evicted = fifo_queue.popleft()
                    frames[frames.index(evicted)] = page
                    fifo_queue.append(page)
                else:
                    evicted = min(frames, key=lambda p: last_used.get(p, -1))
                    frames[frames.index(evicted)] = page
                explanation = f"Page {page} is not in memory, so it is a fault and replaces page {evicted}."
            if name == "lru":
                last_used[page] = index
            if evicted is None:
                if len(frames) <= frame_count:
                    explanation = f"Page {page} is not in memory, so it is a fault and fills an empty frame."
            if result == "FAULT" and evicted is not None:
                explanation = f"Page {page} is not in memory, so it is a fault and replaces page {evicted}."

        events.append({
            "step": index,
            "time": index,
            "action": "PAGE_HIT" if result == "HIT" else "PAGE_FAULT",
            "page": page,
            "frames": frames + [None] * (frame_count - len(frames)),
            "evicted_page": evicted,
            "result": result,
            "fifo_queue": list(fifo_queue) if name == "fifo" else None,
            "lru_recency": dict(last_used) if name == "lru" else None,
            "explanation": explanation if result == "FAULT" and evicted is not None else (
                f"Page {page} is already in memory, so this is a hit." if result == "HIT"
                else f"Page {page} is not in memory, so it is a fault and fills an empty frame."
            ),
        })

    total = len(references)
    return {
        "events": events,
        "total_hits": hits,
        "total_faults": faults,
        "hit_rate": round(hits / total * 100, 2),
        "fault_rate": round(faults / total * 100, 2),
        "assumptions": [
            "Every referenced page can be loaded",
            "No disk or backing-store delay",
            f"{name.upper()} page-replacement policy",
        ],
    }
