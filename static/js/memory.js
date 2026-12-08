let memoryPlayer = null;
document.getElementById("memory-example").onclick = () => {
  document.getElementById("memory-algorithm").value = "fifo";
  document.getElementById("memory-refs").value = "1, 2, 3, 1, 4, 2";
  document.getElementById("memory-frames").value = "3";
  OSimu.notify("Memory page-replacement example loaded.");
};

document.getElementById("run-memory").onclick = async () => {
  const error = document.getElementById("memory-error");
  error.textContent = "";
  try {
    const refs = document.getElementById("memory-refs").value.split(",").map(v => v.trim()).filter(v => v !== "").map(Number);
    const data = await OSimu.post("/api/page-replacement", {
      algorithm: document.getElementById("memory-algorithm").value,
      reference_string: refs,
      frame_count: Number(document.getElementById("memory-frames").value),
    });
    OSimu.notify(`${document.getElementById("memory-algorithm").value.toUpperCase()} page-replacement simulation started.`);
    if (memoryPlayer) memoryPlayer.stop();
    memoryPlayer = OSimu.createPlayer({
      prev:"memory-prev", next:"memory-next", play:"memory-play", pause:"memory-pause", step:"memory-step"
    }, data.events, (event, index) => {
      const previousFrames = index > 0 ? data.events[index - 1].frames : null;
      const page = document.getElementById("memory-page");
      page.textContent = event.page === null ? "—" : event.page;
      page.classList.toggle("changed", event.page !== null);
      document.getElementById("memory-explanation").textContent = event.explanation;
      const result = document.getElementById("memory-result");
      result.textContent = event.result;
      result.className = `status ${event.result.toLowerCase()}`;
      result.classList.toggle("changed", event.result !== "INITIAL");
      const view = document.getElementById("memory-frames-view");
      view.innerHTML = event.frames.map((frame, frameIndex) => {
        const changed = previousFrames && previousFrames[frameIndex] !== frame;
        const label = changed ? `Frame ${frameIndex + 1} changed to ${frame === null ? "empty" : `page ${frame}`}` : `Frame ${frameIndex + 1}, ${frame === null ? "empty" : `page ${frame}`}`;
        return `<div class="frame-unit"><span>Frame ${frameIndex + 1}</span><div class="frame-slot${frame !== null ? " filled" : ""}${changed ? " changed" : ""}" aria-label="${label}" title="${changed ? "Changed this step" : ""}">${frame === null ? "Empty" : frame}</div></div>`;
      }).join("");
      page.setAttribute("aria-label", event.page === null ? "No page referenced yet" : `Page ${event.page}`);
    });
    document.getElementById("memory-results-content").innerHTML = `<div class="averages"><div class="average"><span>Page hits</span><strong>${data.total_hits}</strong></div><div class="average"><span>Page faults</span><strong>${data.total_faults}</strong></div><div class="average"><span>Hit rate</span><strong>${data.hit_rate}%</strong></div><div class="average"><span>Fault rate</span><strong>${data.fault_rate}%</strong></div></div>`;
  } catch (err) {
    error.textContent = err.message;
    OSimu.notify(`Could not start memory simulation: ${err.message}`, "error");
  }
};
