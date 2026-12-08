# OSimu — Project Preparation & Build Guide

**Purpose:** This document is both a learning guide for the developer and a build specification that can be given to an AI coding assistant. Read the learning sections first, then use the implementation specification and prompts to build the project in small, verifiable steps.

---

## 1. Project at a glance

### What is OSimu?

OSimu is an interactive **Operating System concepts simulator**. It demonstrates how an operating system can schedule processes on a CPU, manage memory frames, and reason about safe resource allocation.

It is an educational simulator, not a real operating system. It does not control the computer's actual CPU, RAM, processes, or devices. Instead, it accepts a small model of processes and resources, runs well-defined algorithms on that model, and visualizes the results.

### The three core modules

1. **CPU scheduling:** FCFS, non-preemptive SJF, and Round Robin.
2. **Memory management:** FIFO and LRU page replacement.
3. **Deadlock avoidance:** Banker's safety algorithm.

The dashboard should make the algorithms understandable through tables, timelines, step-by-step execution, and summary metrics.

### Suggested stack

- Python 3
- Flask for a small HTTP API
- HTML and CSS
- Vanilla JavaScript for interaction and rendering
- Chart.js only if it genuinely helps; a custom Gantt chart can be built with HTML/CSS
- Python `unittest` for automated tests
- Git and GitHub for version control

Keep the algorithms in plain Python modules. Flask should only validate requests, call the algorithms, and return results. The browser should display the results.

---

## 2. What problem does the project solve?

Operating Systems courses teach algorithms using tables and hand-worked examples. It can be difficult to see how a process moves through a ready queue, how a page fault changes memory, or why a resource-allocation state is safe.

OSimu turns those ideas into experiments:

- Change process arrival times, burst times, priorities, or the Round Robin quantum.
- See how the CPU execution order and performance metrics change.
- Change the page-reference string and frame count to compare FIFO and LRU.
- Enter resource matrices and see whether a safe execution order exists.

The educational value is in making the algorithm's decisions visible—not in claiming that the simulator is a production OS.

---

## 3. Core Operating Systems concepts

### 3.1 Process

A process is a program in execution. For the CPU scheduler, represent each process with:

- `pid`: unique process identifier, such as P1
- `arrival_time`: time at which it enters the ready queue
- `burst_time`: total CPU time it needs
- `priority`: optional integer, reserved for future priority scheduling

For the first version, all burst times are CPU burst times. Do not model I/O blocking unless deliberately adding that as an extension.

### 3.2 CPU scheduling

The CPU scheduler decides which ready process gets the CPU next.

Important terms:

- **Arrival time (AT):** when a process becomes ready.
- **Burst time (BT):** total CPU execution time required.
- **Completion time (CT):** time at which the process finishes.
- **Turnaround time (TAT):** total time from arrival to completion.
- **Waiting time (WT):** total time spent waiting in the ready queue.
- **Response time (RT):** time from arrival until the process first gets the CPU.
- **Context switch:** changing the CPU from one process to another. In this educational version, context-switch overhead is not included in the calculations unless explicitly implemented.

Formulas:

- `TAT = CT - AT`
- `WT = TAT - BT` for the simple CPU-only model used here
- `RT = first_start_time - AT`
- `Average WT = sum(WT) / number_of_processes`
- `Average TAT = sum(TAT) / number_of_processes`

Waiting time formula assumes no I/O waiting and no other blocked periods.

### 3.3 FCFS — First Come, First Served

**Type:** Non-preemptive.

The process that arrives first gets the CPU first. Once it starts, it runs until its CPU burst finishes.

Implementation idea:

1. Sort processes by arrival time, using input order or PID as a stable tie-breaker.
2. Keep a variable `current_time`, initially zero.
3. If the next process has not arrived, move time forward to its arrival time. This creates an idle interval.
4. Start the process, record its first start time, and run it for its full burst time.
5. Record completion time.
6. Calculate waiting, turnaround, and response times.

Example:

| Process | Arrival | Burst |
|---|---:|---:|
| P1 | 0 | 5 |
| P2 | 1 | 3 |
| P3 | 2 | 1 |

Execution: P1 from 0–5, P2 from 5–8, P3 from 8–9.

- P1: CT=5, TAT=5, WT=0
- P2: CT=8, TAT=7, WT=4
- P3: CT=9, TAT=7, WT=6

Average WT = 3.33; average TAT = 6.33.

Strength: simple and low scheduling overhead.
Weakness: a long process at the front can make short processes wait. This is often called the convoy effect.

### 3.4 SJF — Shortest Job First

**Type for this project:** Non-preemptive SJF.

Whenever the CPU becomes free, choose the arrived process with the smallest remaining burst time. Since this is non-preemptive, once selected it runs to completion.

Implementation idea:

1. At `current_time`, collect all unfinished processes with `arrival_time <= current_time`.
2. If none are ready, advance time to the next arrival.
3. Otherwise choose the ready process with the smallest burst time.
4. Use arrival time and then PID/input order as deterministic tie-breakers.
5. Run it to completion and record metrics.
6. Repeat until every process has completed.

Strength: can reduce average waiting time when burst times are known.
Weakness: long jobs may starve if short jobs keep arriving. Real systems may not know exact future CPU burst lengths.

**Important:** Clearly label this module “Non-preemptive SJF”. Do not accidentally implement Shortest Remaining Time First and call it SJF.

### 3.5 Round Robin (RR)

**Type:** Preemptive, time-sharing.

Each ready process gets up to a fixed time slice called the **time quantum**. If it has not finished when the quantum expires, it goes to the back of the ready queue.

Implementation concepts:

- Use a FIFO queue/deque for ready processes.
- Track each process's remaining burst time.
- Run a process for `min(quantum, remaining_time)`.
- Add processes that arrive during that time interval to the ready queue.
- If the running process still has remaining work, append it to the queue.
- If it finishes, record its completion time.
- Record the first time it runs to calculate response time.

A robust event order is important. For a time slice ending at time `t`, first add processes whose arrival times are `<= t` to the ready queue, then re-queue the unfinished running process. Document this tie-handling rule and use it consistently.

Example:

| Process | Arrival | Burst |
|---|---:|---:|
| P1 | 0 | 5 |
| P2 | 1 | 3 |
| P3 | 2 | 1 |

Quantum = 2.

One valid timeline, using the event-order rule above:

- P1: 0–2
- P2: 2–4
- P3: 4–5
- P1: 5–7
- P2: 7–8
- P1: 8–9

Metrics:

- P1: CT=9, TAT=9, WT=4, RT=0
- P2: CT=8, TAT=7, WT=4, RT=1
- P3: CT=5, TAT=3, WT=2, RT=2

Strength: fairer CPU access and good responsiveness for interactive workloads.
Weakness: a very small quantum causes many context switches; a very large quantum makes RR behave more like FCFS. This simulator does not charge context-switch overhead unless that extension is implemented.

### 3.6 Gantt chart / execution timeline

A Gantt chart is a visual timeline showing which process used the CPU during each interval.

Represent each segment as:

```json
{
  "process": "P1",
  "start": 0,
  "end": 2
}
```

An idle interval can use `"process": "IDLE"`.

Render segments in order, with widths proportional to their duration. Show start and end times. The timeline is a visualization of the algorithm's output; it should not independently calculate scheduling decisions.

### 3.7 Virtual memory and page replacement

Virtual memory allows a process to use an address space that is mapped to physical memory. In this simplified module, a **page-reference string** represents the sequence of page numbers accessed, and a fixed number of **frames** represents available physical-memory slots.

A **page hit** occurs when the requested page is already in a frame.
A **page fault** occurs when it is not present and must be loaded.

For this project, each reference is treated as one page access. The simulator does not model disk latency, dirty pages, TLBs, or actual virtual addresses.

#### FIFO — First In, First Out

When all frames are full and a new page is needed, remove the page that has been in memory the longest.

Implementation options:

- Maintain a queue of pages in load order.
- On a fault, if there is free space, insert the page.
- Otherwise evict the queue's oldest page and insert the new page.
- A hit does not change FIFO order.

#### LRU — Least Recently Used

When all frames are full and a new page is needed, remove the page that has not been accessed for the longest time.

Implementation options:

- Maintain the last-used index/time for each page, or
- Maintain an ordered structure where a hit updates recency.

On a fault, evict the page with the oldest last-used position. A hit updates that page's recency.

#### Example

Reference string: `1, 2, 3, 1, 4, 2`; frames: 3.

For FIFO:

| Reference | Frames after access | Result |
|---:|---|---|
| 1 | 1, -, - | Fault |
| 2 | 1, 2, - | Fault |
| 3 | 1, 2, 3 | Fault |
| 1 | 1, 2, 3 | Hit |
| 4 | 4, 2, 3 | Fault |
| 2 | 4, 2, 3 | Hit |

Total: 4 page faults, 2 hits.

For this particular reference string and frame count, LRU also has 4 faults and 2 hits. Do not assume the algorithms always have the same result; use other test strings to compare them.

The output should include a row for every reference, showing the requested page, frame contents after access, and hit/fault result.

### 3.8 Deadlock and Banker's algorithm

A deadlock is a situation in which a group of processes is permanently waiting for resources held by one another.

Four necessary conditions commonly associated with deadlock are:

1. Mutual exclusion
2. Hold and wait
3. No preemption
4. Circular wait

**Banker's algorithm** is a deadlock-avoidance method. It checks whether the system can allow all processes to finish in some order without running out of resources.

Inputs:

- **Available:** number of currently available instances of each resource type.
- **Max:** maximum number of each resource type a process may need.
- **Allocation:** number of each resource type currently allocated to each process.
- **Need:** remaining possible requirement.

Formula:

`Need = Max - Allocation`

Safety algorithm:

1. Set `Work = Available`.
2. Set `Finish[i] = false` for each process.
3. Find an unfinished process whose `Need[i] <= Work` for every resource type.
4. Pretend that process finishes and releases its allocation: `Work = Work + Allocation[i]`.
5. Mark it finished and add it to the safe sequence.
6. Repeat until no more process can be selected.
7. If every process finished, the state is safe. Otherwise it is unsafe.

A safe state means there is at least one order in which every process can finish. An unsafe state does not necessarily mean the system is already deadlocked; it means safety cannot be guaranteed from the supplied state.

Example:

Available = `[3, 3, 2]`

| Process | Allocation | Max | Need |
|---|---|---|---|
| P0 | 0,1,0 | 7,5,3 | 7,4,3 |
| P1 | 2,0,0 | 3,2,2 | 1,2,2 |
| P2 | 3,0,2 | 9,0,2 | 6,0,0 |
| P3 | 2,1,1 | 2,2,2 | 0,1,1 |
| P4 | 0,0,2 | 4,3,3 | 4,3,1 |

A safe sequence is P1 → P3 → P4 → P0 → P2.

The implementation must validate that all matrices have matching dimensions, values are non-negative integers, and Allocation never exceeds Max.

**Scope:** Implement the safety check only. Do not claim to implement full resource-request handling unless that feature is added and tested separately.

---

## 4. Product requirements

### Required user experience

The home page should introduce OSimu and provide three module cards or tabs:

- CPU Scheduling
- Page Replacement
- Banker's Algorithm

A separate process-state visualizer is optional. It is not required for the first working version.

Each module should have:

1. A clear title and short explanation.
2. An input form with sensible defaults or a “Load example” button.
3. A Run/Simulate button.
4. Input validation with helpful error messages.
5. Results displayed in tables/visualizations.
6. A reset button.

### CPU Scheduling screen

Inputs:

- Process ID
- Arrival time
- Burst time
- Scheduling algorithm
- Time quantum, shown only for Round Robin

Outputs:

- Gantt chart with idle intervals
- Per-process CT, TAT, WT, and RT
- Average WT and average TAT
- Optional comparison table for FCFS, SJF, and RR using the same workload

### Page Replacement screen

Inputs:

- Page-reference string, e.g. `7, 0, 1, 2, 0, 3`
- Number of frames
- Algorithm: FIFO or LRU

Outputs:

- Step-by-step frame table
- Hit/fault status for each reference
- Total page hits
- Total page faults
- Page-fault rate = faults / number of references × 100

### Banker's Algorithm screen

Inputs:

- Number of processes
- Number of resource types
- Allocation matrix
- Max matrix
- Available vector

Outputs:

- Need matrix
- Safe or unsafe status
- Safe sequence if one exists
- A brief explanation of the safety-check process

### Quality requirements

- Keep the UI responsive on laptop and mobile widths.
- Use consistent labels and number formats.
- Never silently accept invalid input.
- Avoid hard-coded answers for sample inputs.
- The same input should always produce the same output.
- Provide sample inputs that users can load and modify.
- Do not use an LLM to calculate algorithm results. The algorithms must be deterministic Python code.

---

## 5. Suggested project structure

```text
osimu/
├── app.py
├── requirements.txt
├── README.md
├── algorithms/
│   ├── __init__.py
│   ├── cpu_scheduling.py
│   ├── page_replacement.py
│   └── bankers.py
├── tests/
│   ├── __init__.py
│   ├── test_cpu_scheduling.py
│   ├── test_page_replacement.py
│   └── test_bankers.py
├── templates/
│   └── index.html
└── static/
    ├── css/
    │   └── style.css
    └── js/
        ├── app.js
        ├── cpu.js
        ├── memory.js
        └── bankers.js
```

### Responsibility of each part

- `app.py`: Flask app, routes, JSON parsing, input validation, error responses.
- `algorithms/cpu_scheduling.py`: pure functions for FCFS, non-preemptive SJF, and Round Robin.
- `algorithms/page_replacement.py`: pure functions for FIFO and LRU.
- `algorithms/bankers.py`: Need matrix calculation and safety algorithm.
- `tests/`: algorithm-level tests, independent of the browser.
- `templates/index.html`: page structure.
- `static/css/style.css`: layout and visual design.
- `static/js/`: collect inputs, call API routes, and render results.

A pure algorithm function should not read Flask request objects, access the database, or generate HTML. It should receive normal Python values and return normal Python data structures.

---

## 6. API design

Keep the API small. Suggested endpoints:

### `POST /api/scheduling`

Example request:

```json
{
  "algorithm": "rr",
  "quantum": 2,
  "processes": [
    {"pid": "P1", "arrival_time": 0, "burst_time": 5},
    {"pid": "P2", "arrival_time": 1, "burst_time": 3},
    {"pid": "P3", "arrival_time": 2, "burst_time": 1}
  ]
}
```

The response should contain:

- `segments`: ordered Gantt chart segments
- `metrics`: one record per process
- `averages`: average waiting and turnaround time

### `POST /api/page-replacement`

Example request:

```json
{
  "algorithm": "lru",
  "frames": 3,
  "reference_string": [1, 2, 3, 1, 4, 2]
}
```

The response should contain:

- `steps`: one record per page reference
- `total_hits`
- `total_faults`
- `fault_rate`

Each step should show the referenced page, frame contents, and whether it was a hit or fault.

### `POST /api/bankers`

Example request:

```json
{
  "available": [3, 3, 2],
  "allocation": [
    [0, 1, 0],
    [2, 0, 0],
    [3, 0, 2],
    [2, 1, 1],
    [0, 0, 2]
  ],
  "max": [
    [7, 5, 3],
    [3, 2, 2],
    [9, 0, 2],
    [2, 2, 2],
    [4, 3, 3]
  ]
}
```

The response should contain:

- `need`
- `is_safe`
- `safe_sequence`
- optionally `trace`, showing Work after each selected process

Use appropriate HTTP status codes. Invalid user input should return a 400 response with a readable error message. Unexpected server errors should not expose stack traces to the user.

---

## 7. How to build it without AI

The best way to understand OSimu is to build it manually in layers. You do not need to know Flask or frontend development before you start the algorithms.

### Step 1: Write examples by hand

Before coding each algorithm:

1. Pick a small input.
2. Work through the algorithm on paper.
3. Record every queue/frame/resource change.
4. Calculate the expected result.
5. Use this as the first test case.

This makes it possible to detect whether your program is wrong.

### Step 2: Implement pure Python functions

Start with functions that accept data and return results. For example:

```python
def fcfs(processes):
    # Sort and schedule processes.
    # Build execution segments.
    # Calculate metrics.
    # Return structured results.
    pass
```

Do not build the UI at this stage.

### Step 3: Test the functions

Use small, hand-calculated examples. Then test edge cases:

- Processes arrive after time zero.
- The CPU is idle before the first process arrives.
- Two processes arrive at the same time.
- A process finishes exactly at a time-quantum boundary.
- A page is referenced repeatedly.
- The number of frames is one.
- A process initially needs zero additional resources.
- No safe sequence exists.

### Step 4: Add Flask

Create routes that accept JSON, validate it, call the pure functions, and return JSON. Test routes with a REST client or browser developer tools.

### Step 5: Build the frontend

Create forms and tables first. Then add the Gantt chart and frame-by-frame visualization. Keep the frontend as a renderer of backend results.

### Step 6: Integrate and polish

Test the full user flow from entering data to viewing results. Add sample inputs, reset controls, responsive styling, and error messages.

### Step 7: Document it

The README should explain:

- What OSimu does and does not do
- Technologies used
- How to install and run it
- Algorithms and assumptions
- Example inputs
- Screenshots or a short demo
- Tests and known limitations

---

## 8. Seven-day implementation plan

This is a focused schedule. Prioritize a correct working core over extra features.

| Day | Main work | Completion target |
|---|---|---|
| 1 | Understand scheduling; implement FCFS and non-preemptive SJF | Tested scheduling functions |
| 2 | Implement Round Robin and Gantt segment output | All three schedulers tested |
| 3 | Implement FIFO and LRU | Page-step table and metrics tested |
| 4 | Implement Banker's safety algorithm | Safe/unsafe cases tested |
| 5 | Flask API and frontend structure | All modules callable from UI |
| 6 | Visualizations, validation, responsive styling | Complete end-to-end application |
| 7 | Bug fixing, README, demo, interview revision | Reliable, explainable project |

If time becomes limited, complete CPU scheduling and page replacement first, then Banker's algorithm. Do not leave the core algorithms untested just to add animations or decorative features.

---

## 9. Testing checklist

### CPU scheduling

- Empty process list is rejected.
- Duplicate process IDs are rejected.
- Negative arrival or burst times are rejected.
- Burst time must be greater than zero.
- Round Robin quantum must be greater than zero.
- CPU idle time before an arrival is represented.
- All processes eventually complete.
- `TAT = CT - AT` for every process.
- `WT = TAT - BT` for this CPU-only model.
- Response time is never negative.
- Gantt segments are chronological and have positive duration.

### Page replacement

- Frame count must be a positive integer.
- Reference string must contain valid page identifiers.
- Empty reference string is rejected.
- Every reference produces exactly one step.
- Hits do not increase the fault count.
- Faults plus hits equal the number of references.
- No frame contains duplicate pages.
- FIFO hits do not change insertion order.
- LRU hits update recency.
- Fault rate is between 0 and 100 percent.

### Banker's algorithm

- Matrix dimensions must match.
- All values must be non-negative integers.
- Allocation must not exceed Max.
- `Need = Max - Allocation`.
- A process can finish only when every Need value is less than or equal to Work.
- On simulated completion, its Allocation is added back to Work.
- A safe result contains every process exactly once.
- An unsafe result must not invent a safe sequence.

---

## 10. Interview preparation

Be ready to explain the following in your own words.

### Project-level questions

**What is OSimu?**  
OSimu is an educational simulator that visualizes three OS topics: CPU scheduling, page replacement, and deadlock avoidance. It lets users change inputs and observe how standard algorithms behave.

**Does it actually schedule your computer's processes?**  
No. It simulates scheduling using user-supplied process data. It does not interact with the host operating system's process scheduler.

**Why did you separate algorithms from Flask?**  
It keeps the core logic independent of the web framework. The algorithms can be tested directly, reused by another interface, and debugged without making HTTP requests.

**Why use Python?**  
Python makes it straightforward to express and test the algorithms and has a simple ecosystem for building a small API with Flask.

**How did you test correctness?**  
Compare outputs against manually worked examples, then test edge cases and invariants such as total CPU execution equalling total burst time.

### CPU scheduling questions

1. What is the difference between preemptive and non-preemptive scheduling?
2. Why can FCFS cause the convoy effect?
3. Why can SJF reduce average waiting time?
4. What is the difference between SJF and Shortest Remaining Time First?
5. Why is Round Robin suitable for time-sharing?
6. What happens when the quantum is too small or too large?
7. What are waiting, turnaround, response, and completion times?
8. How does the ready queue change during Round Robin?
9. How do you handle CPU idle time?
10. What assumptions does your simulator make about context-switch overhead?

### Memory questions

1. What is virtual memory?
2. What is a page and what is a frame?
3. What is a page fault?
4. How do FIFO and LRU choose a victim page?
5. Why does an LRU hit change recency but a FIFO hit does not?
6. What is Belady's anomaly?
7. What is the difference between a page fault and a page hit?
8. How is page-fault rate calculated?

### Deadlock questions

1. What are the four necessary conditions for deadlock?
2. What is the difference between prevention, avoidance, and detection?
3. What are Available, Max, Allocation, and Need?
4. Why is `Need = Max - Allocation`?
5. What does a safe sequence mean?
6. Does an unsafe state always mean deadlock has occurred?
7. Why does a process release its allocated resources in the safety simulation?

### Be prepared to discuss limitations

- The scheduler uses a simplified CPU-only model and does not simulate I/O blocking.
- Context-switch overhead is excluded unless separately modelled.
- Non-preemptive SJF assumes burst times are known.
- The memory module models page references and frames, not real RAM or disk operations.
- Banker's module checks safety; it does not implement a complete operating-system resource manager.
- The application is educational and does not modify the host OS.

Being clear about limitations is better than overstating what the project does.

---

## 11. Resume description

Use this only after implementing and testing the stated features.

**OSimu — Interactive OS Resource Management Simulator** | *Python, Flask, JavaScript*

- Built an interactive OS simulator implementing CPU scheduling (FCFS, SJF, Round Robin), memory management (FIFO, LRU), and deadlock avoidance using Banker's Algorithm.
- Developed a dashboard with Gantt charts, step-by-step execution, and performance comparisons to visualize process scheduling, page faults, and safe resource allocation.

Do not claim features that are not present in the final implementation.

---

# 12. AI coding assistant handoff specification

The following section is written to be pasted into an AI coding assistant or agent. It gives the project context, technical boundaries, expected behaviour, and working method.

## Project instruction

You are helping build **OSimu**, an educational Operating System Resource Management Simulator.

### Objective

Build a working web application that allows users to explore:

1. CPU scheduling: FCFS, non-preemptive SJF, Round Robin.
2. Page replacement: FIFO and LRU.
3. Deadlock avoidance: Banker's safety algorithm.

The app must be correct, understandable, testable, and suitable for a final-year CSE student's technical interview.

### Non-negotiable rules

- Do not pretend this is a real operating system or that it controls actual machine processes or memory.
- Do not use an LLM or external AI API to calculate algorithm results. Implement deterministic algorithms in Python.
- Do not hard-code output for sample inputs.
- Keep algorithms independent of Flask and the frontend.
- Validate all inputs on the backend, even if the frontend also validates them.
- Use clear variable names and comments that explain non-obvious logic.
- Do not introduce a database, authentication, Docker, or unnecessary frameworks for this scope.
- Do not add features before the core algorithms and tests work.
- Do not silently change algorithm definitions or assumptions.
- Use non-preemptive SJF, not SRTF.
- Document Round Robin's simultaneous-arrival/quantum-expiry ordering rule.
- Do not claim full Banker's resource-request handling; the required feature is the safety algorithm.

### Required output contracts

**Scheduling result:**

```json
{
  "algorithm": "rr",
  "segments": [
    {"process": "P1", "start": 0, "end": 2},
    {"process": "P2", "start": 2, "end": 4}
  ],
  "metrics": [
    {
      "pid": "P1",
      "arrival_time": 0,
      "burst_time": 5,
      "completion_time": 9,
      "turnaround_time": 9,
      "waiting_time": 4,
      "response_time": 0
    }
  ],
  "averages": {
    "waiting_time": 4.0,
    "turnaround_time": 9.0
  }
}
```

This is an illustrative shape, not a hard-coded expected response for every input.

**Page replacement result:**

```json
{
  "algorithm": "fifo",
  "steps": [
    {
      "page": 1,
      "frames": [1, null, null],
      "result": "fault"
    }
  ],
  "total_hits": 2,
  "total_faults": 4,
  "fault_rate": 66.67
}
```

**Banker's result:**

```json
{
  "need": [[7, 4, 3]],
  "is_safe": true,
  "safe_sequence": ["P1", "P3", "P4", "P0", "P2"],
  "trace": []
}
```

The example matrices and result shapes must be checked for consistency during implementation. Return a trace that makes the Work vector updates understandable.

### Development workflow

Work in small stages. At the start of each stage:

1. State which files you intend to create or modify.
2. Explain the design briefly.
3. Implement only that stage.
4. Run tests or provide exact commands the developer can run.
5. Explain the important functions and decisions.
6. List assumptions, limitations, and any unresolved issues.

Do not generate the entire application in one huge response. The developer needs to understand and defend the implementation.

### Suggested build order

**Stage 1 — Repository inspection and setup**
- Inspect the existing repository before changing anything.
- If it is empty, create the suggested project structure.
- Create `requirements.txt` and a minimal Flask health route.
- Explain how to create a virtual environment and run the app.

**Stage 2 — CPU scheduling**
- Implement FCFS, non-preemptive SJF, and Round Robin in `algorithms/cpu_scheduling.py`.
- Return execution segments and per-process metrics.
- Add unit tests for normal cases, ties, idle CPU, late arrivals, and Round Robin edge cases.
- Verify all calculations using hand-worked examples.

**Stage 3 — Page replacement**
- Implement FIFO and LRU in `algorithms/page_replacement.py`.
- Return a state snapshot for every reference.
- Add tests for hits, faults, repeated pages, one frame, and invalid input.

**Stage 4 — Banker's algorithm**
- Implement matrix validation, Need calculation, and safety checking in `algorithms/bankers.py`.
- Return a safe sequence or an unsafe result and a useful trace.
- Add tests for safe, unsafe, zero-need, and invalid matrix cases.

**Stage 5 — Flask API**
- Add the three POST endpoints described in this document.
- Return JSON with consistent structures.
- Use HTTP 400 for invalid inputs and useful error messages.
- Add route tests where practical.

**Stage 6 — Frontend**
- Build a clean dashboard with three module tabs or sections.
- Provide example inputs, input validation, run/reset actions, and clear results.
- Render the CPU Gantt chart and process metrics.
- Render page-frame states after each reference.
- Render the Banker's Need matrix, safe status, sequence, and Work trace.
- Keep rendering logic separate for each module.

**Stage 7 — Final quality**
- Run the full test suite.
- Check all three modules through the browser.
- Check mobile/laptop layout.
- Improve README and add screenshots/demo instructions.
- Identify any feature that is incomplete; never claim it is complete.

### Definition of done

The project is ready when:

- All three modules work from the browser.
- All algorithms are implemented as independent Python functions.
- Invalid input produces understandable errors.
- Results are generated from inputs, not hard-coded.
- Unit tests cover normal and edge cases.
- The UI makes each algorithm's decisions visible.
- The README explains setup, algorithms, assumptions, and limitations.
- The student can explain the code and manually work through at least one example per algorithm.

### First instruction to the coding assistant

Begin with **Stage 1 only**. Inspect the repository and tell me what is already present. Do not overwrite existing files without explaining why. Then set up the smallest working Flask project and explain how to run it locally. Wait for confirmation before proceeding to Stage 2.
