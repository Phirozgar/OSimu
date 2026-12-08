window.OSimu = {
  notify(message, type = "success") {
    const container = document.getElementById("toast-container");
    const toast = document.createElement("div");
    const icon = document.createElement("span");
    const text = document.createElement("span");
    const dismiss = document.createElement("button");
    const iconByType = {success: "✓", error: "!", info: "i"};

    toast.className = `toast toast-${type}`;
    toast.setAttribute("role", type === "error" ? "alert" : "status");
    icon.className = "toast-icon";
    icon.setAttribute("aria-hidden", "true");
    icon.textContent = iconByType[type] || iconByType.info;
    text.className = "toast-message";
    text.textContent = message;
    dismiss.className = "toast-dismiss";
    dismiss.type = "button";
    dismiss.setAttribute("aria-label", "Dismiss notification");
    dismiss.textContent = "×";
    toast.append(icon, text, dismiss);
    container.appendChild(toast);

    const timeout = setTimeout(() => toast.remove(), 5000);
    dismiss.addEventListener("click", () => {
      clearTimeout(timeout);
      toast.remove();
    });
  },
  async post(url, body) {
    const response = await fetch(url, {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify(body),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || "The request failed.");
    return data;
  },
  createPlayer(buttonIds, events, onEvent, durationInputId) {
    let index = 0;
    let timer = null;
    const prev = document.getElementById(buttonIds.prev);
    const next = document.getElementById(buttonIds.next);
    const play = document.getElementById(buttonIds.play);
    const pause = document.getElementById(buttonIds.pause);
    const step = document.getElementById(buttonIds.step);
    const durationInput = durationInputId ? document.getElementById(durationInputId) : null;

    function stop() {
      if (timer !== null) clearTimeout(timer);
      timer = null;
      play.disabled = false;
      pause.disabled = true;
    }
    function getDuration() {
      if (!durationInput) return 700;
      const seconds = durationInput.valueAsNumber;
      if (!Number.isFinite(seconds) || seconds < 0.25 || seconds > 10) {
        durationInput.setCustomValidity("Choose a step duration from 0.25 to 10 seconds.");
        durationInput.reportValidity();
        return null;
      }
      durationInput.setCustomValidity("");
      return seconds * 1000;
    }
    function scheduleNext() {
      const duration = getDuration();
      if (duration === null) {
        stop();
        return;
      }
      timer = setTimeout(() => {
        timer = null;
        if (index < events.length - 1) {
          index++;
          render();
          if (index < events.length - 1) scheduleNext();
        } else {
          stop();
        }
      }, duration);
    }
    function render() {
      index = Math.max(0, Math.min(index, events.length - 1));
      onEvent(events[index], index);
      step.textContent = `Step ${index} / ${events.length - 1}`;
      prev.disabled = index === 0;
      next.disabled = index === events.length - 1;
      if (index === events.length - 1) stop();
    }
    prev.onclick = () => { stop(); index--; render(); };
    next.onclick = () => { stop(); index++; render(); };
    play.onclick = () => {
      if (timer !== null) return;
      if (index >= events.length - 1) index = 0;
      if (getDuration() === null) return;
      play.disabled = true;
      pause.disabled = false;
      window.OSimu.notify("Trace playback started.", "info");
      scheduleNext();
    };
    pause.onclick = () => {
      stop();
      window.OSimu.notify("Trace playback paused.", "info");
    };
    render();
    return { stop, reset() { stop(); index = 0; render(); } };
  },
  escapeHtml(value) {
    return String(value).replace(/[&<>"']/g, c => ({ "&":"&amp;", "<":"&lt;", ">":"&gt;", '"':"&quot;", "'":"&#39;" }[c]));
  }
};

const themeToggle = document.getElementById("theme-toggle");
const themeLabel = document.getElementById("theme-label");

function setTheme(isDark, savePreference) {
  document.documentElement.dataset.theme = isDark ? "dark" : "light";
  document.querySelector('meta[name="theme-color"]').content = isDark ? "#1f1f1f" : "#f4f7fb";
  themeToggle.setAttribute("aria-checked", String(isDark));
  themeToggle.setAttribute("aria-label", `Switch to ${isDark ? "light" : "dark"} mode`);
  themeLabel.textContent = isDark ? "Dark mode" : "Light mode";
  if (savePreference) {
    try {
      localStorage.setItem("osimu-theme", isDark ? "dark" : "light");
    } catch (error) {
      console.warn("OSimu could not save the theme preference.", error);
    }
  }
}

setTheme(document.documentElement.dataset.theme === "dark", false);
themeToggle.addEventListener("click", () => {
  setTheme(themeToggle.getAttribute("aria-checked") !== "true", true);
});

document.querySelectorAll("[data-module]").forEach(button => {
  button.addEventListener("click", () => {
    const name = button.dataset.module;
    document.querySelectorAll(".module").forEach(section => section.classList.toggle("active", section.id === name));
    document.querySelectorAll(".nav-link").forEach(link => link.classList.toggle("active", link.dataset.module === name));
  });
});

document.querySelectorAll(".tab").forEach(button => {
  button.addEventListener("click", () => {
    const panel = button.dataset.tab;
    const workspace = button.closest(".workspace");
    workspace.querySelectorAll(".tab").forEach(tab => tab.classList.toggle("active", tab === button));
    workspace.querySelectorAll(".tab-panel").forEach(tabPanel => tabPanel.classList.toggle("active", tabPanel.id === panel));
  });
});
