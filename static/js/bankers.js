let bankersPlayer = null;

function parseVector(value) {
  return value.split(",").map(v => v.trim()).filter(v => v !== "").map(Number);
}
function parseMatrix(value) {
  return value.split(/\n/).map(row => parseVector(row)).filter(row => row.length);
}

function resizeVector(value, count) {
  const entries = parseVector(value);
  while (entries.length < count) entries.push(0);
  return entries.slice(0, count).join(", ");
}

function resizeMatrix(value, processCount, resourceCount) {
  const rows = parseMatrix(value);
  while (rows.length < processCount) rows.push([]);
  return rows.slice(0, processCount)
    .map(row => resizeVector(row.join(", "), resourceCount))
    .join("\n");
}

function updateProcessRowGuides() {
  const processCount = Number(document.getElementById("bankers-processes").value);
  ["allocation-row-guide", "maximum-row-guide"].forEach(id => {
    document.getElementById(id).innerHTML = Array.from(
      {length: processCount},
      (_, index) => `<span>P${index}</span>`
    ).join("");
  });
}

function updateBankersDimensions() {
  const processCount = Number(document.getElementById("bankers-processes").value);
  const resourceCount = Number(document.getElementById("bankers-resources").value);
  const allocation = document.getElementById("bankers-allocation");
  const maximum = document.getElementById("bankers-maximum");
  allocation.value = resizeMatrix(allocation.value, processCount, resourceCount);
  maximum.value = resizeMatrix(maximum.value, processCount, resourceCount);
  document.getElementById("bankers-available").value = resizeVector(
    document.getElementById("bankers-available").value,
    resourceCount
  );
  allocation.rows = processCount;
  maximum.rows = processCount;
  updateProcessRowGuides();
}

document.getElementById("bankers-example").onclick = () => {
  document.getElementById("bankers-processes").value = "5";
  document.getElementById("bankers-resources").value = "3";
  document.getElementById("bankers-available").value = "3, 3, 2";
  document.getElementById("bankers-allocation").value = "0,1,0\n2,0,0\n3,0,2\n2,1,1\n0,0,2";
  document.getElementById("bankers-maximum").value = "7,5,3\n3,2,2\n9,0,2\n2,2,2\n4,3,3";
  updateBankersDimensions();
  OSimu.notify("Banker's safety example loaded.");
};

function matrixTable(title, matrix, headers) {
  const head = headers.map(h => `<th>${OSimu.escapeHtml(h)}</th>`).join("");
  const body = matrix.map((row, i) => `<tr><th scope="row">P${i}</th>${row.map(v => `<td>${v}</td>`).join("")}</tr>`).join("");
  return `<h3>${title}</h3><table class="matrix"><thead><tr><th>Process</th>${head}</tr></thead><tbody>${body}</tbody></table>`;
}

document.getElementById("run-bankers").onclick = async () => {
  const error = document.getElementById("bankers-error");
  error.textContent = "";
  try {
    const available = parseVector(document.getElementById("bankers-available").value);
    const allocation = parseMatrix(document.getElementById("bankers-allocation").value);
    const maximum = parseMatrix(document.getElementById("bankers-maximum").value);
    const data = await OSimu.post("/api/bankers", {available, allocation, maximum});
    OSimu.notify("Banker's safety check started.");
    if (bankersPlayer) bankersPlayer.stop();
    bankersPlayer = OSimu.createPlayer({
      prev:"bankers-prev", next:"bankers-next", play:"bankers-play", pause:"bankers-pause", step:"bankers-step"
    }, data.events, (event, index) => {
      const previousEvent = index > 0 ? data.events[index - 1] : null;
      const vectorMarkup = (vector, previous, changedAll) => `[${vector.map((value, resourceIndex) => {
        const changed = changedAll || Boolean(previous && previous[resourceIndex] !== value);
        return `<span class="vector-value${changed ? " changed" : ""}">R${resourceIndex + 1}: ${value}</span>`;
      }).join(", ")}]`;
      const work = document.getElementById("bankers-work");
      work.innerHTML = vectorMarkup(event.work, previousEvent && previousEvent.work, false);
      const candidate = document.getElementById("bankers-candidate");
      candidate.textContent = event.process || "—";
      candidate.classList.toggle("changed", Boolean(event.process && previousEvent && previousEvent.process !== event.process));
      const candidateNeed = document.getElementById("bankers-candidate-need");
      candidateNeed.innerHTML = event.candidate_need
        ? vectorMarkup(event.candidate_need, previousEvent && previousEvent.candidate_need, Boolean(previousEvent && previousEvent.process !== event.process))
        : "—";
      const canFinish = document.getElementById("bankers-can-finish");
      canFinish.textContent = event.can_finish === null ? "—" : event.can_finish ? "Yes" : "No";
      canFinish.classList.toggle("changed", event.can_finish !== null && (!previousEvent || previousEvent.can_finish !== event.can_finish));
      document.getElementById("bankers-explanation").textContent = event.explanation;
      const completedBefore = data.events.slice(0, index + 1)
        .filter(traceEvent => traceEvent.action === "PROCESS_COMPLETED")
        .map(traceEvent => traceEvent.process);
      document.getElementById("bankers-sequence").innerHTML = completedBefore.length
        ? completedBefore.map((pid, sequenceIndex) => `<span class="sequence-item${event.action === "PROCESS_COMPLETED" && event.process === pid ? " changed" : ""}">${pid}</span>`).join('<span class="queue-arrow">→</span>')
        : "Not established";
    }, "bankers-step-duration");
    const resourceCount = available.length;
    const headers = Array.from({length: resourceCount}, (_, i) => `R${i + 1}`);
    const sequenceText = data.is_safe ? data.safe_sequence.join(" → ") : "No safe sequence";
    document.getElementById("bankers-matrices").innerHTML = `<div class="safe-banner ${data.is_safe ? "safe" : "unsafe"}">${data.is_safe ? "SAFE STATE" : "UNSAFE STATE"} — ${sequenceText}</div>${matrixTable("Need Matrix", data.need, headers)}${matrixTable("Allocation Matrix", allocation, headers)}${matrixTable("Maximum Matrix", maximum, headers)}<p><b>Available:</b> [${available.join(", ")}]</p>`;
  } catch (err) {
    error.textContent = err.message;
    OSimu.notify(`Could not run Banker's safety check: ${err.message}`, "error");
  }
};

document.getElementById("bankers-processes").addEventListener("change", updateBankersDimensions);
document.getElementById("bankers-resources").addEventListener("change", updateBankersDimensions);
updateBankersDimensions();
