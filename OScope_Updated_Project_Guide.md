# OSimu — Updated Project Preparation & Build Guide

## 1. Project overview

**OSimu** is an interactive Operating Systems learning and simulation platform. It helps students learn OS concepts, experiment with algorithms, visualize each execution step, and understand *why* the algorithm made each decision.

OSimu should not feel like a page where a student enters values and receives an answer. It should teach the concept, let the student run an experiment, and explain the result.

### Product promise

For each supported topic, a student should be able to:

1. **Learn** the concept through concise explanations, terminology, analogies, and worked examples.
2. **Visualize** an algorithm's execution step by step, including the system state and the reason behind each decision.
3. **Experiment** by changing inputs and comparing how different algorithms behave.

### What OSimu is — and is not

- It is an educational simulator of selected OS algorithms.
- It is not a real operating-system kernel, process manager, memory manager, or deadlock controller.
- Algorithm results must be computed deterministically by the Python implementation.
- The frontend visualizes backend-generated execution traces.
- An AI tutor may be added as an optional enhancement, but the platform must work fully without an AI key or external AI service.

**Suggested resume title:**  
**OSimu — Interactive Operating Systems Learning & Simulation Platform**

---

## 2. Recommended technology stack

Keep the stack small enough to finish and understand in one week.

| Layer | Technology | Purpose |
|---|---|---|
| Backend | Python + Flask | API and simulation orchestration |
| Algorithms | Pure Python | Deterministic OS algorithm implementations |
| Frontend | HTML, CSS, JavaScript | Learning interface and interactions |
| Charts | Chart.js or custom HTML/CSS | Optional metrics charts |
| Testing | Python `unittest` or `pytest` | Algorithm and API tests |
| Version control | Git + GitHub | Source control |

Avoid adding a database, authentication, Docker, or complex frameworks in the first version. They do not materially improve the core learning experience.

---

## 3. Product structure and user experience

### Main navigation

- **Home:** introduction and module cards.
- **CPU Scheduling Lab**
- **Memory Management Lab**
- **Deadlock Lab**
- **Practice:** optional if time permits.
- **About / How to use:** scope and simulator assumptions.

Each lab should have five consistent areas:

1. **Learn:** concept, terminology, assumptions, and a worked example.
2. **Experiment:** input controls and algorithm selection.
3. **Simulation:** visual state, execution timeline, and step controls.
4. **Explanation:** what happened at the current step and why.
5. **Results:** final output, metrics, and comparisons.

Use tabs, expandable sections, or distinct panels to keep the interface readable.

---

## 4. Module A — CPU Scheduling Lab

### Concepts to teach

- What a process is.
- What the CPU scheduler does.
- Arrival time (AT), burst time (BT), completion time (CT).
- Turnaround time (TAT), waiting time (WT), response time (RT).
- Ready queue.
- Preemptive vs. non-preemptive scheduling.
- Time quantum and context switching.

A useful analogy: processes are tasks waiting for a single service counter (the CPU). The scheduling algorithm decides which task gets served next.

### Algorithms in scope

1. **FCFS (First Come, First Served):** non-preemptive; processes run in arrival order.
2. **SJF (Shortest Job First):** non-preemptive; among arrived processes, select the one with the shortest burst time.
3. **Round Robin (RR):** preemptive; each ready process gets up to a fixed time quantum, then returns to the back of the ready queue if unfinished.

The first version uses **non-preemptive SJF**, not SRTF.

### Inputs

- Process ID
- Arrival time
- Burst time
- Time quantum (Round Robin only)

Allow users to add and remove processes. Validate unique process IDs, non-negative arrival times, and positive burst times and quantum.

### What the simulation should show

- Current simulation time.
- Currently running process or CPU idle state.
- Ready queue and its order.
- Remaining burst time for each process.
- Gantt chart / execution timeline.
- Plain-language explanation of the current event.
- Previous, Next, Play, and Pause controls.
- At completion: CT, TAT, WT, RT for each process, plus averages.

Formulas:

- `TAT = CT - AT`
- `WT = TAT - BT`
- `RT = first_start_time - AT`

### Worked Round Robin example

| Process | Arrival Time | Burst Time |
|---|---:|---:|
| P1 | 0 | 5 |
| P2 | 1 | 3 |
| P3 | 2 | 1 |

Time quantum = 2.

Under the event-order convention below:

| Time interval | Process |
|---|---|
| 0–2 | P1 |
| 2–4 | P2 |
| 4–5 | P3 |
| 5–7 | P1 |
| 7–8 | P2 |
| 8–9 | P1 |

Use this as an implementation and visualization test case.

### Round Robin event-order convention

At a quantum boundary `t`:

1. Add all processes that arrived at or before `t` and have not already entered the ready queue.
2. If the running process is unfinished, append it to the back of the ready queue.
3. Select the next process from the front.

Document and apply this convention consistently, especially when a new process arrives exactly as a quantum expires.

### Scope assumptions

- Single CPU.
- No I/O blocking or process suspension.
- Context-switch overhead is excluded.
- Integer time units.
- Idle periods are represented explicitly when no process is ready.

---

## 5. Module B — Memory Management Lab

### Concepts to teach

- Why programs use memory.
- Pages and frames.
- Virtual memory and page references.
- Page hit vs. page fault.
- Page replacement and why a replacement policy is needed.

For this simulator, assume every referenced page can be loaded; do not model backing-store timing.

### Algorithms in scope

1. **FIFO (First In, First Out):** evict the page that has been in memory the longest.
2. **LRU (Least Recently Used):** evict the page that has not been used for the longest time.

### Inputs

- Page reference string, e.g. `1, 2, 3, 1, 4, 2`
- Number of frames

Validate a non-empty reference string and a positive integer frame count.

### What the simulation should show

For each page reference:

- Current page.
- Frame contents after the reference.
- Hit or page fault.
- Evicted page, if any.
- Explanation of why the page was kept or replaced.
- Previous, Next, Play, and Pause controls.

At the end, show total hits, page faults, and hit/fault rates. Allow FIFO and LRU to run on the same input for comparison.

### Worked example

Reference string: `1, 2, 3, 1, 4, 2`  
Number of frames: `3`

FIFO:

| Reference | Frames after reference | Result |
|---:|---|---|
| 1 | `[1, -, -]` | Fault |
| 2 | `[1, 2, -]` | Fault |
| 3 | `[1, 2, 3]` | Fault |
| 1 | `[1, 2, 3]` | Hit |
| 4 | `[4, 2, 3]` | Fault — evicts 1 |
| 2 | `[4, 2, 3]` | Hit |

Total: **4 page faults and 2 hits**.

Implementation details:
- FIFO hits do not change insertion order.
- LRU hits update recency.
- FIFO and LRU happen to produce the same totals for this example, but do not assume they always do.

---

## 6. Module C — Deadlock Lab: Banker's Safety Algorithm

### Concepts to teach

- What a resource is.
- What a deadlock is.
- Four necessary deadlock conditions: mutual exclusion, hold and wait, no preemption, and circular wait.
- Safe state vs. unsafe state.
- Allocation, Maximum, Need, Available, and Work vectors.
- Why a safe sequence matters.

Be precise: an **unsafe state is not necessarily a deadlocked state**. It means the safety algorithm cannot establish a sequence in which all processes can finish with the currently available resources.

### Algorithm in scope

Implement the **Banker's safety algorithm**. The first version checks whether the supplied state is safe and, if so, returns a safe sequence.

The separate resource-request algorithm is outside the first-week scope.

### Inputs

- Number of processes.
- Number of resource types.
- Available vector.
- Allocation matrix.
- Maximum-claim matrix.

Calculate:

`Need = Max - Allocation`

Validate matrix dimensions, non-negative values, and that each maximum claim is at least the corresponding allocation.

### What the simulation should show

- Available vector.
- Allocation matrix.
- Maximum matrix.
- Need matrix.
- Current Work vector.
- Which unfinished process can run and why.
- Resources released when a process finishes.
- Updated Work vector.
- Safe sequence, or an explanation that no safe sequence was found.

Provide step controls so users can follow the safety check one process at a time.

### Worked example

Available: `[3, 3, 2]`

| Process | Allocation | Maximum | Need |
|---|---|---|---|
| P0 | `[0, 1, 0]` | `[7, 5, 3]` | `[7, 4, 3]` |
| P1 | `[2, 0, 0]` | `[3, 2, 2]` | `[1, 2, 2]` |
| P2 | `[3, 0, 2]` | `[9, 0, 2]` | `[6, 0, 0]` |
| P3 | `[2, 1, 1]` | `[2, 2, 2]` | `[0, 1, 1]` |
| P4 | `[0, 0, 2]` | `[4, 3, 3]` | `[4, 3, 1]` |

A valid safe sequence is:

`P1 → P3 → P4 → P0 → P2`

Core logic:

1. Set `Work = Available`.
2. Mark every process unfinished.
3. Find an unfinished process whose `Need <= Work` for every resource type.
4. Treat that process as completed and update `Work = Work + Allocation[process]`.
5. Repeat until all processes finish or no eligible process remains.

---

## 7. Core architecture: execution traces

A basic calculator returns only the final answer. OSimu must also return a **step-by-step execution trace** that the frontend can replay.

### Why traces matter

One trace powers:

- Previous / Next.
- Play / Pause.
- Step-by-step explanations.
- Dynamic Gantt chart.
- Ready queue and process-state updates.
- Memory-frame updates.
- Banker's Work-vector updates.
- Final results and metrics.

Python computes the result and trace. JavaScript presents the trace. Do not implement a second copy of the algorithms in JavaScript.

### Suggested trace structure

This is an illustrative event shape; keep the schema consistent and document any module-specific fields.

```json
{
  "events": [
    {
      "step": 1,
      "time": 0,
      "action": "PROCESS_STARTED",
      "process": "P1",
      "state": {
        "ready_queue": [],
        "remaining_times": {
          "P1": 5,
          "P2": 3,
          "P3": 1
        }
      },
      "explanation": "P1 is the only process that has arrived, so it gets the CPU."
    },
    {
      "step": 2,
      "time": 2,
      "action": "QUANTUM_EXPIRED",
      "process": "P1",
      "state": {
        "ready_queue": ["P2", "P3", "P1"],
        "remaining_times": {
          "P1": 3,
          "P2": 3,
          "P3": 1
        }
      },
      "explanation": "P1 used its time quantum and still has work remaining, so it moves to the back of the ready queue."
    }
  ],
  "summary": {}
}
```

Each event should contain enough state for the frontend to render that step without re-running the algorithm. For this small educational project, prefer complete state snapshots; they simplify backward/forward playback.

### Trace requirements by module

**CPU scheduling events** can include:
- Process arrival.
- CPU idle interval.
- Process started.
- Execution interval completed.
- Quantum expired.
- Process completed.

Include time, relevant process, ready queue, remaining times, and explanation.

**Memory events** should include:
- Referenced page.
- Hit or fault.
- Frame contents after the reference.
- Evicted page, if any.
- FIFO queue or LRU recency state, where useful.
- Explanation.

**Banker's events** should include:
- Current Work vector.
- Candidate process considered.
- Whether its Need can be satisfied.
- Process selected/completed.
- Allocation released.
- Updated Work vector.
- Explanation.

### Playback implementation

The frontend stores a current event index:

- `0` means the initial state.
- Next increments the index.
- Previous decrements it.
- Play advances through events.
- Pause stops playback.
- Reaching the end stops playback.

Use a browser interval for playback and clean it up when pausing, changing simulations, or leaving a module. The backend returns the full trace before playback starts.

---

## 8. Backend architecture and API

### Suggested project structure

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

Keep algorithm functions independent of Flask. This makes them easier to test and explain.

### Suggested API endpoints

#### `POST /api/scheduling`

Example request:

```json
{
  "algorithm": "round_robin",
  "processes": [
    {"id": "P1", "arrival_time": 0, "burst_time": 5},
    {"id": "P2", "arrival_time": 1, "burst_time": 3},
    {"id": "P3", "arrival_time": 2, "burst_time": 1}
  ],
  "quantum": 2
}
```

Return `events`, `gantt_chart`, `process_metrics`, `averages`, and `assumptions`.

#### `POST /api/page-replacement`

Example request:

```json
{
  "algorithm": "fifo",
  "reference_string": [1, 2, 3, 1, 4, 2],
  "frame_count": 3
}
```

Return `events`, `total_hits`, `total_faults`, `hit_rate`, `fault_rate`, and `assumptions`.

#### `POST /api/bankers`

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
  "maximum": [
    [7, 5, 3],
    [3, 2, 2],
    [9, 0, 2],
    [2, 2, 2],
    [4, 3, 3]
  ]
}
```

Return `need`, `events`, `is_safe`, `safe_sequence` (when safe), and `assumptions`.

Use consistent JSON response shapes and helpful validation errors with appropriate HTTP status codes.

---

## 9. Frontend design guidance

Prioritize clarity over visual complexity. A student should always know which algorithm is running, what the current step represents, what the system state is, why the algorithm made its decision, and what happens next.

### Suggested visual components

**CPU lab**
- Process input table and algorithm selector.
- Gantt timeline.
- Ready queue.
- Process table with remaining burst times.
- Current-step explanation.
- Metrics table.

**Memory lab**
- Reference-string and frame-count inputs.
- Frame slots.
- Current reference and hit/fault indicator.
- Eviction highlight.
- Step explanation.
- FIFO vs. LRU comparison.

**Deadlock lab**
- Allocation, Maximum, and Need matrices.
- Available / Work vector.
- Current candidate process.
- Safe-sequence progress.
- Resource-release explanation.

Use color consistently, but never rely on color alone. Pair visual states with labels such as `RUNNING`, `WAITING`, `HIT`, `FAULT`, `SAFE`, and `UNSAFE`.

### Learning content

For each topic, include:
- Plain-language definition.
- Why the concept matters.
- Algorithm's decision rule.
- Small worked example.
- Common misconception or exam tip.

This can be static content. It does not require an AI model.

---

## 10. Optional practice and AI features

These are enhancements, not launch requirements.

### Practice mode

If the core modules are complete, add one or two:
- Multiple-choice questions.
- Predict the next scheduled process.
- Predict which page FIFO/LRU will evict.
- Predict whether a process can safely finish in Banker's algorithm.
- Reveal the correct answer with an explanation.

### Optional AI OS tutor

An AI tutor could answer concept questions or explain a trace event in simpler language. However:

- The simulator must work without AI.
- Never ask an LLM to calculate scheduling, page replacement, or Banker's results.
- Never expose API keys in frontend code.
- If included, route requests through Flask and keep the feature optional.
- Ground answers in OSimu's assumptions and the current module.
- If free, reliable AI access is unavailable, skip this feature rather than delaying the core project.

---

## 11. Testing checklist

### CPU scheduling
- FCFS with different arrival times.
- FCFS with an initial CPU idle period.
- SJF where a shorter process arrives while another is running.
- SJF with multiple ready processes.
- Round Robin with one process.
- Round Robin with arrivals during a time slice.
- Round Robin where a process finishes before its quantum expires.
- Round Robin where a process arrives exactly at a quantum boundary.
- Verify CT, TAT, WT, RT, and averages.
- Verify total Gantt execution duration equals total CPU burst time.

### Memory management
- Empty input rejected.
- Invalid frame count rejected.
- All references fit in frames.
- Repeated page references.
- FIFO hit does not alter FIFO order.
- LRU hit updates recency.
- Hits + faults equals number of references.
- Worked example produces four FIFO faults.

### Banker's algorithm
- Worked example returns a safe sequence.
- Unsafe state is detected.
- Need is calculated correctly.
- A process is selected only when every Need component is <= Work.
- Allocation is added back to Work after simulated completion.
- Invalid dimensions and Max < Allocation are rejected.

### Trace and UI
- Every event has a valid step number and explanation.
- Previous and Next show the correct snapshot.
- Play and Pause work repeatedly.
- A new simulation resets playback.
- Final metrics match the backend summary.
- Invalid input produces a readable error rather than a broken page.

---

## 12. Seven-day implementation plan

| Day | Main goal | Deliverable |
|---|---|---|
| 1 | CPU algorithms | FCFS, non-preemptive SJF, Round Robin, and tests |
| 2 | CPU traces | Event snapshots, Gantt data, metrics, tested example |
| 3 | Memory algorithms | FIFO/LRU, traces, and tests |
| 4 | Banker's algorithm | Safety check, trace, safe sequence, and tests |
| 5 | Flask + frontend | API integration, navigation, inputs, basic layout |
| 6 | Learning experience | Step playback, explanations, visual states, concept lessons |
| 7 | Finish and verify | Comparison, bug fixes, README, demo, interview practice |

If behind schedule, prioritize:
1. Correct algorithms.
2. Reliable tests.
3. Trace generation.
4. Working step-by-step visualizations.
5. Accurate learning explanations.
6. Styling and optional practice features.

Do not sacrifice correctness for animations or decorative design.

---

## 13. How to build OSimu without AI

You should be able to explain and manually reproduce the core project.

For each algorithm:

1. Write down the input and output.
2. Work through a small example by hand.
3. Identify the data structures needed.
4. Write pseudocode.
5. Implement it as a pure Python function.
6. Add tests for normal cases and edge cases.
7. Add trace events at the exact moments decisions occur.
8. Connect the function to a Flask endpoint.
9. Render the returned trace in the frontend.
10. Compare the displayed result against the hand-worked example.

### Suggested data structures

| Algorithm | Useful data structures |
|---|---|
| FCFS | Sorted list / queue |
| Non-preemptive SJF | Ready-process list; select minimum burst time |
| Round Robin | FIFO queue |
| FIFO page replacement | Queue plus set for membership checks |
| LRU page replacement | Ordered structure or recency list |
| Banker's safety algorithm | Matrices, vectors, completion boolean list |

Remember the distinction: the **algorithm** determines what happens, the **trace** records what happened, and the **frontend** displays it.

---

## 14. Interview preparation

### 30-second project overview

“OSimu is an interactive Operating Systems learning and simulation platform. It covers CPU scheduling, page replacement, and deadlock avoidance. Instead of only returning final answers, it generates step-by-step execution traces that the frontend uses to visualize process queues, Gantt charts, memory frames, and Banker's safety checks. I built the algorithms in Python and used Flask APIs to connect them to a JavaScript interface.”

Use this only if those features are actually implemented.

### Questions to prepare

**Project and architecture**
1. Why did you build OSimu?
2. Why Python and Flask?
3. Why are algorithms separate from Flask routes?
4. What is an execution trace, and why use one?
5. How does the frontend move backward and forward through a simulation?
6. How do you validate user input?
7. How did you test correctness?

**CPU scheduling**
8. Difference between FCFS, SJF, and Round Robin?
9. Preemptive vs. non-preemptive scheduling?
10. How are waiting time and turnaround time calculated?
11. What happens if the CPU has no ready process?
12. Why does Round Robin use a queue?
13. What happens when a process arrives at the exact time a quantum expires?
14. What is the effect of changing the time quantum?

**Memory**
15. Difference between a page and a frame?
16. What is a page fault?
17. How do FIFO and LRU choose a victim page?
18. Why does an LRU hit update recency but a FIFO hit does not?

**Deadlocks**
19. What are the four necessary deadlock conditions?
20. Difference between safe and unsafe state?
21. How is Need calculated?
22. Why is Allocation added to Work after a process finishes?
23. Does an unsafe state prove that the system is deadlocked?

Be transparent about what is implemented, what is simulated, and what is outside the project's scope. Do not claim OS-level process or memory control.

---

## 15. Resume description

Use only bullets that match the final implementation.

**OSimu — Interactive Operating Systems Learning & Simulation Platform** | *Python, Flask, JavaScript*

- Developed an interactive OS learning platform implementing CPU scheduling (FCFS, SJF, Round Robin), page replacement (FIFO, LRU), and deadlock avoidance using Banker's Algorithm.
- Generated step-by-step execution traces to visualize scheduling decisions, ready queues, Gantt charts, memory-frame states, and safe resource-allocation sequences.
- Built interactive learning modules with execution explanations and algorithm comparisons to help users explore OS behavior under different inputs.

If comparison or learning modules are not complete, remove or rewrite the corresponding claims.

---

## 16. LLM coding handoff prompt

Give this prompt and the project guide to a coding assistant. Work in stages rather than asking it to generate the entire application at once.

```text
You are helping me build OSimu, an interactive Operating Systems learning and
simulation platform. Read the complete project guide before writing code.

PRODUCT GOAL
OSimu must teach concepts, let users experiment with algorithms, and visualize
how each result was reached. It must not be only an input-output calculator.

STACK
- Python and Flask backend
- Pure Python algorithm modules
- HTML, CSS, and vanilla JavaScript frontend
- unittest or pytest

CORE MODULES
1. CPU scheduling: FCFS, non-preemptive SJF, Round Robin
2. Page replacement: FIFO and LRU
3. Deadlock: Banker's safety algorithm

NON-NEGOTIABLE ARCHITECTURE
- Implement algorithm logic in pure Python, independent of Flask routes.
- The backend must generate a deterministic execution trace for each run.
- Each event must contain enough state for the frontend to render that step
  without re-running the algorithm.
- Include a plain-language explanation for every meaningful decision.
- The frontend must support Previous, Next, Play, and Pause using the trace.
- Final summaries and visualized traces must come from the same backend run.
- Do not duplicate algorithm logic in JavaScript.
- Do not use an LLM/API to calculate algorithm outputs.
- The core project must work without an AI key or external AI service.
- Validate inputs and return useful errors.
- Add automated tests, including edge cases.
- Follow the assumptions and event-order rules in the guide.
- Do not add authentication, a database, Docker, or unrelated features.

WORKING METHOD
Before editing, inspect the existing project and explain the proposed files and
changes. Preserve working code and avoid unnecessary rewrites. Implement one
module at a time. After each module:
1. Run its tests.
2. Show the test results.
3. Explain the algorithm and important implementation choices.
4. List files changed.
5. Give exact commands to run the app.

IMPLEMENTATION ORDER
Stage 1: CPU algorithms and unit tests.
Stage 2: CPU execution traces and metrics.
Stage 3: FIFO/LRU algorithms, traces, and tests.
Stage 4: Banker's safety algorithm, trace, and tests.
Stage 5: Flask endpoints and request validation.
Stage 6: Frontend learning pages and input forms.
Stage 7: Trace playback, visualizations, and explanations.
Stage 8: Integration testing, responsive polish, and README.

DEFINITION OF DONE
A user can open each module, learn the concept, enter custom inputs, run an
algorithm, step backward and forward through its trace, play/pause the trace,
read why each decision happened, and inspect correct final results. The
worked examples in the guide pass automated tests.

Do not claim a feature is complete unless it has been implemented and tested.
If a requirement is ambiguous, ask one focused question before making a major
architectural assumption.
```

---

## 17. Final scope checklist

- [ ] The three learning modules explain their concepts accurately.
- [ ] FCFS, non-preemptive SJF, Round Robin, FIFO, LRU, and Banker's safety check work.
- [ ] Backend algorithms are separate from Flask routes.
- [ ] Each module returns a step-by-step execution trace.
- [ ] Every trace event includes the state needed by the visualizer.
- [ ] Previous, Next, Play, and Pause work.
- [ ] Explanations describe why decisions happen.
- [ ] Final results match the trace.
- [ ] Input validation and automated tests are present.
- [ ] README explains setup, algorithms, assumptions, and limitations.
- [ ] You can explain the implementation without relying on an AI-generated answer.

**The key differentiator:** OSimu does not merely implement OS algorithms. It makes them understandable by showing their decisions and changing system state as they execute.
