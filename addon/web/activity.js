(() => {
  const install = () => {
    const root = document.getElementById("lofi-activity");
    if (!root || root.hasChildNodes()) return;
    const counts = JSON.parse(root.dataset.counts);
    const hasAnswers = Object.keys(counts).length > 0;
    const dayMs = 86400000;
    // Calendar arithmetic uses UTC midnight for each local date, including DST days.
    const localDay = () => {
      const now = new Date();
      return Date.UTC(now.getFullYear(), now.getMonth(), now.getDate());
    };
    const key = day => new Date(day).toISOString().slice(0, 10);
    const count = day => counts[key(day)] || 0;
    const format = options => new Intl.DateTimeFormat("en", { timeZone: "UTC", ...options });
    const fullDate = format({ month: "short", day: "numeric", year: "numeric" });
    const monthName = format({ month: "short" });
    const monthYear = format({ month: "long", year: "numeric" });
    const weekDay = format({ weekday: "short" });
    const answerText = n => `${n.toLocaleString()} ${n === 1 ? "answer" : "answers"}`;
    const monday = day => day - ((new Date(day).getUTCDay() + 6) % 7) * dayMs;
    let today = localDay();
    let selected = today;
    let scale = "year";

    root.innerHTML = `
      <header>
        <h2>Study activity</h2>
        <strong class="streak"></strong>
        <div class="scales" role="group" aria-label="Calendar view">
          <button type="button" data-scale="year">Year</button>
          <button type="button" data-scale="month">Month</button>
          <button type="button" data-scale="week">Week</button>
        </div>
      </header>
      <div class="period">
        <button type="button" class="prev" aria-label="Previous period">‹</button>
        <button type="button" class="range" title="Go to today"></button>
        <button type="button" class="next" aria-label="Next period">›</button>
        <span class="total"></span>
      </div>
      <div class="calendar" role="group" aria-label="Answers by day"></div>
      <footer>
        <span class="detail" aria-live="polite"></span>
        <span class="legend" aria-hidden="true">Less
          <i></i><i data-level="1"></i><i data-level="2"></i><i data-level="3"></i><i data-level="4"></i>More
        </span>
      </footer>`;
    const find = selector => root.querySelector(selector);
    const calendar = find(".calendar");
    const buddy = root.parentElement.querySelector("#lofi-bunny");
    const describe = day => {
      const label = day === today ? "Today" : fullDate.format(day);
      find(".detail").textContent = `${label} · ${answerText(count(day))}`;
    };
    const start = offset => {
      const date = new Date(selected);
      const year = date.getUTCFullYear();
      if (scale === "year") return Date.UTC(year + offset, 0, 1);
      if (scale === "month") return Date.UTC(year, date.getUTCMonth() + offset, 1);
      return monday(selected) + offset * 7 * dayMs;
    };
    const updateToday = () => {
      let streak = 0;
      let day = count(today) ? today : today - dayMs;
      while (count(day)) {
        streak++;
        day -= dayMs;
      }
      find(".streak").textContent = `${streak}-day streak`;
      if (buddy) {
        const n = count(today);
        buddy.querySelector("span").textContent = !n ? "Ready to study" :
          n >= 25 ? "Bunny is delighted!" : "Bunny is happy!";
        buddy.querySelector("progress").value = Math.min(n, 25);
        buddy.querySelector("small").textContent = `${answerText(n)} today`;
      }
    };
    const draw = () => {
      const from = start(0), until = start(1);
      const year = scale === "year", month = scale === "month";
      const offset = (from - monday(from)) / dayMs;
      const first = new Date(from);
      root.dataset.scale = scale;
      for (const button of root.querySelectorAll("button[data-scale]")) {
        button.setAttribute("aria-pressed", String(button.dataset.scale === scale));
      }
      find(".range").textContent = year ? first.getUTCFullYear() :
        month ? monthYear.format(from) :
        fullDate.formatRange(from, until - dayMs);
      find(".next").disabled = until > today;
      find(".prev").disabled = first.getUTCFullYear() <= 1970;
      const fragment = document.createDocumentFragment();
      calendar.style.setProperty("--weeks", Math.ceil(((until - from) / dayMs + offset) / 7));
      if (!year) {
        for (let i = 0; i < 7; i++) {
          const label = document.createElement("span");
          label.textContent = weekDay.format(monday(from) + i * dayMs);
          fragment.append(label);
        }
      }
      let total = 0, active = 0;
      const cells = [];
      for (let d = from; d < until; d += dayMs) {
        const date = new Date(d);
        const index = (d - from) / dayMs + offset;
        const week = Math.floor(index / 7);
        if (year && date.getUTCDate() === 1) {
          const label = document.createElement("span");
          label.textContent = monthName.format(d);
          label.style.gridArea = `1 / ${week + 1} / 2 / span 4`;
          fragment.append(label);
        }
        const cell = document.createElement("button");
        cell.type = "button";
        cell.className = "day";
        cell.style.gridRow = String((year ? index % 7 : week) + 2);
        cell.style.gridColumn = String((year ? week : index % 7) + 1);
        cell.tabIndex = -1;
        cell.disabled = d > today;
        const n = cell.disabled ? 0 : count(d);
        if (!cell.disabled) {
          total += n;
          if (n) active++;
          cells.push(cell);
          cell.value = String(d);
          cell.dataset.level = n >= 100 ? 4 : n >= 50 ? 3 : n >= 20 ? 2 : n ? 1 : 0;
          cell.title = `${fullDate.format(d)} · ${answerText(n)}`;
        }
        if (d === today) cell.setAttribute("aria-current", "date");
        cell.setAttribute("aria-label", cell.title || fullDate.format(d));
        if (!year) cell.textContent = date.getUTCDate();
        fragment.append(cell);
      }
      const last = cells.length - 1;
      let current = Math.min(last, (selected - from) / dayMs);
      cells[current].tabIndex = 0;
      calendar.replaceChildren(fragment);
      calendar.onkeydown = event => {
        const jump = { ArrowUp: year ? -1 : -7, ArrowDown: year ? 1 : 7,
          ArrowLeft: year ? -7 : -1, ArrowRight: year ? 7 : 1 }[event.key];
        if (!jump) return;
        event.preventDefault();
        cells[current].tabIndex = -1;
        current = Math.max(0, Math.min(last, cells.indexOf(event.target) + jump));
        cells[current].tabIndex = 0;
        cells[current].focus();
      };
      find(".total").textContent = `${answerText(total)} · ${active} ${active === 1 ? "day" : "days"}`;
      showSelection();
    };
    const showSelection = () => {
      if (hasAnswers) describe(selected);
      else find(".detail").textContent = "Your first answer here starts your streak.";
    };
    const preview = event => {
      if (event.target.matches(".day:enabled")) describe(Number(event.target.value));
    };
    calendar.addEventListener("mouseover", preview);
    calendar.addEventListener("focusin", preview);
    calendar.onmouseleave = showSelection;
    calendar.onclick = event => {
      if (!event.target.matches(".day:enabled")) return;
      selected = Number(event.target.value);
      if (scale === "year") {
        scale = "month";
        draw();
        find(".day[tabindex='0']").focus();
      }
      describe(selected);
    };
    for (const button of root.querySelectorAll("button[data-scale]")) {
      button.onclick = () => {
        if (scale === button.dataset.scale) return;
        scale = button.dataset.scale;
        draw();
      };
    }
    find(".prev").onclick = () => { selected = start(-1); draw(); };
    find(".next").onclick = () => { selected = start(1); draw(); };
    find(".range").onclick = () => { selected = today; draw(); };
    updateToday();
    draw();
    const timer = setInterval(() => {
      if (localDay() === today) return;
      today = selected = localDay();
      updateToday();
      draw();
    }, 60000);
    window.addEventListener("pagehide", () => clearInterval(timer), { once: true });
  };
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", install, { once: true });
  } else install();
})();
