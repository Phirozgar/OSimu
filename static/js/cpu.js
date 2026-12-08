let cpuPlayer = null;
let cpuProcessCount = 0;
const cpuHighlight = (element, changed) => element.classList.toggle("changed", changed);

function processRow(pid = `P${cpuProcessCount + 1}`, arrival = 0, burst = 1) {
  cpuProcessCount++;
  const row = document.createElement("div");
  row.className = "process-row";
  row.innerHTML = `<input class="pid" value="${OSimu.escapeHtml(pid)}" aria-label="Process ID"><input class="arrival" type="number" min="0" value="${arrival}" aria-label="Arrival time (AT)"><input class="burst" type="number" min="1" value="${burst}" aria-label="Burst time (BT)"><button class="remove-process" aria-label="Remove process ${OSimu.escapeHtml(pid)}">×</button>`;
  row.querySelector(".remove-process").onclick = () => row.remove();
  return row;
}

function renderProcessDefaults() {
  const table = document.getElementById("process-table");
  table.innerHTML = "";
  cpuProcessCount = 0;
  table.append(processRow("P1", 0, 5), processRow("P2", 1, 3), processRow("P3", 2, 1));
}

renderProcessDefaults();
document.getElementById("add-process").onclick = () => document.getElementById("process-table").append(processRow());
document.getElementById("cpu-example").onclick = () => {
  const table = document.getElementById("process-table");
  table.innerHTML = ""; cpuProcessCount = 0;
  table.append(processRow("P1", 0, 5), processRow("P2", 1, 3), processRow("P3", 2, 1));
  document.getElementById("cpu-algorithm").value = "round_robin";
  document.getElementById("cpu-quantum").value = "2";
  document.getElementById("quantum-field").classList.remove("hidden");
  OSimu.notify("Round Robin worked example loaded.");
};
document.getElementById("cpu-algorithm").onchange = event => {
  document.getElementById("quantum-field").classList.toggle("hidden", event.target.value !== "round_robin");
};

function renderGantt(gantt, time) {
  const container = document.getElementById("cpu-gantt");
  container.innerHTML = "";
  gantt.forEach(segment => {
    const el = document.createElement("div");
    el.className = `gantt-segment ${segment.process === "IDLE" ? "idle" : ""}`;
    if (segment.process !== "IDLE" && time >= segment.start && time < segment.end) el.classList.add("current");
    el.style.flex = `${Math.max(segment.end - segment.start, 1)}`;
    el.innerHTML = `${OSimu.escapeHtml(segment.process)}<small>${segment.start}–${segment.end}</small>`;
    container.appendChild(el);
  });
  if (!gantt.length) container.textContent = "No timeline";
}

document.getElementById("run-cpu").onclick = async () => {
  const error = document.getElementById("cpu-error");
  error.textContent = "";
  const processes = [...document.querySelectorAll(".process-row")].map(row => ({
    id: row.querySelector(".pid").value,
    arrival_time: Number(row.querySelector(".arrival").value),
    burst_time: Number(row.querySelector(".burst").value),
  }));
  try {
    const data = await OSimu.post("/api/scheduling", {
      algorithm: document.getElementById("cpu-algorithm").value,
      processes,
      quantum: Number(document.getElementById("cpu-quantum").value),
    });
    OSimu.notify(`${document.getElementById("cpu-algorithm").selectedOptions[0].text} simulation started.`);
    if (cpuPlayer) cpuPlayer.stop();
    renderGantt(data.gantt_chart, 0);
    cpuPlayer = OSimu.createPlayer({
      prev:"cpu-prev", next:"cpu-next", play:"cpu-play", pause:"cpu-pause", step:"cpu-step"
    }, data.events, (event, index) => {
      const state = event.state;
      const previousState = index > 0 ? data.events[index - 1].state : null;
      const running = document.getElementById("cpu-running");
      const currentTime = document.getElementById("cpu-time");
      const ready = document.getElementById("cpu-ready");
      running.textContent = state.running_process || "IDLE";
      currentTime.textContent = state.time;
      cpuHighlight(running, Boolean(previousState && previousState.running_process !== state.running_process));
      cpuHighlight(currentTime, Boolean(previousState && previousState.time !== state.time));
      const queueChanged = Boolean(previousState && JSON.stringify(previousState.ready_queue) !== JSON.stringify(state.ready_queue));
      ready.innerHTML = state.ready_queue.length
        ? state.ready_queue.map((pid, position) => {
          const moved = queueChanged && previousState.ready_queue.indexOf(pid) !== position;
          return `<span class="queue-item${moved ? " changed" : ""}">${OSimu.escapeHtml(pid)}</span>`;
        }).join('<span class="queue-arrow">→</span>')
        : "Empty";
      cpuHighlight(ready, queueChanged && (!state.ready_queue.length || !previousState.ready_queue.length));
      document.getElementById("cpu-explanation").textContent = event.explanation;
      renderGantt(data.gantt_chart, state.time);
    }, "cpu-step-duration");
    const rows = data.process_metrics.map(p => `<tr><td>${OSimu.escapeHtml(p.id)}</td><td>${p.arrival_time}</td><td>${p.burst_time}</td><td>${p.completion_time}</td><td>${p.turnaround_time}</td><td>${p.waiting_time}</td><td>${p.response_time}</td></tr>`).join("");
    document.getElementById("cpu-results-content").innerHTML = `<p class="field-hint">Times are measured in integer simulation units. CT = completion, TAT = turnaround, WT = waiting, RT = response.</p><div class="table-scroll"><table class="metrics-table"><thead><tr><th>Process ID</th><th>Arrival time (AT)</th><th>Burst time (BT)</th><th>Completion time (CT)</th><th>Turnaround time (TAT)</th><th>Waiting time (WT)</th><th>Response time (RT)</th></tr></thead><tbody>${rows}</tbody></table></div><div class="averages"><div class="average"><span>Average waiting time (WT)</span><strong>${data.averages.average_waiting_time}</strong></div><div class="average"><span>Average turnaround time (TAT)</span><strong>${data.averages.average_turnaround_time}</strong></div></div>`;
  } catch (err) {
    error.textContent = err.message;
    OSimu.notify(`Could not start CPU simulation: ${err.message}`, "error");
  }
};
