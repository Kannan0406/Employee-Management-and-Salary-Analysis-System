/* EmpTrack - shared browser behaviour */
document.addEventListener("DOMContentLoaded", () => {
  // ---- Mobile sidebar ----
  const sidebar = document.getElementById("sidebar");
  const backdrop = document.getElementById("sidebarBackdrop");
  const toggle = document.getElementById("sidebarToggle");

  function closeSidebar() {
    if (!sidebar) return;
    sidebar.classList.remove("open");
    backdrop?.classList.remove("show");
  }

  toggle?.addEventListener("click", () => {
    sidebar?.classList.toggle("open");
    backdrop?.classList.toggle("show");
  });
  backdrop?.addEventListener("click", closeSidebar);
  sidebar?.querySelectorAll("a.nav-link").forEach((link) => {
    link.addEventListener("click", closeSidebar);
  });

  // ---- Delete confirmation ----
  const deleteForm = document.getElementById("deleteForm");
  const deleteName = document.getElementById("deleteName");
  document.querySelectorAll(".js-delete").forEach((button) => {
    button.addEventListener("click", () => {
      if (!deleteForm) return;
      deleteForm.action = button.dataset.action;
      if (deleteName) deleteName.textContent = button.dataset.name;
    });
  });

  // ---- Loading state on forms ----
  document.querySelectorAll("form[data-loading]").forEach((form) => {
    form.addEventListener("submit", () => {
      const button = form.querySelector('button[type="submit"]');
      if (!button || button.dataset.loading === "1") return;
      button.dataset.loading = "1";
      button.disabled = true;
      button.innerHTML =
        '<span class="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>Working…';
    });
  });

  // ---- Flash auto close ----
  window.setTimeout(() => {
    document.querySelectorAll(".flash-stack .alert").forEach((alert) => {
      bootstrap.Alert.getOrCreateInstance(alert).close();
    });
  }, 6000);

  // ---- Query library: copy ----
  document.querySelectorAll(".js-copy-query").forEach((button) => {
    button.addEventListener("click", async () => {
      const card = button.closest(".query-card");
      const code = card?.querySelector("pre code")?.textContent ?? "";
      const original = button.innerHTML;
      try {
        if (navigator.clipboard && window.isSecureContext) {
          await navigator.clipboard.writeText(code);
        } else {
          const area = document.createElement("textarea");
          area.value = code;
          area.style.position = "fixed";
          area.style.opacity = "0";
          document.body.appendChild(area);
          area.select();
          document.execCommand("copy");
          area.remove();
        }
        button.innerHTML = '<i class="bi bi-check2"></i> Copied';
      } catch (error) {
        button.innerHTML = '<i class="bi bi-x-circle"></i> Copy failed';
      }
      window.setTimeout(() => {
        button.innerHTML = original;
      }, 1600);
    });
  });

  // ---- Query library: run ----
  function cell(value) {
    const td = document.createElement("td");
    if (value === null || value === undefined) {
      td.textContent = "NULL";
      td.className = "null-value";
    } else {
      td.textContent = String(value);
    }
    return td;
  }

  function renderResult(container, data) {
    container.innerHTML = "";
    const meta = document.createElement("div");
    meta.className = "result-meta";

    const rowsPill = document.createElement("span");
    rowsPill.className = "result-pill";
    rowsPill.textContent = `${data.row_count} row${data.row_count === 1 ? "" : "s"}`;

    const timePill = document.createElement("span");
    timePill.className = "result-pill";
    timePill.textContent = `${data.execution_ms} ms`;

    meta.append(rowsPill, timePill);
    container.appendChild(meta);

    if (!data.rows.length) {
      const empty = document.createElement("div");
      empty.className = "empty-state compact";
      empty.innerHTML =
        '<i class="bi bi-inbox"></i><h4>No rows returned</h4><p>The query ran correctly but matched no records.</p>';
      container.appendChild(empty);
      return;
    }

    const wrap = document.createElement("div");
    wrap.className = "result-table-wrap";
    const table = document.createElement("table");
    table.className = "table table-clean";

    const thead = document.createElement("thead");
    const headRow = document.createElement("tr");
    data.columns.forEach((column) => {
      const th = document.createElement("th");
      th.textContent = column;
      headRow.appendChild(th);
    });
    thead.appendChild(headRow);

    const tbody = document.createElement("tbody");
    data.rows.forEach((row) => {
      const tr = document.createElement("tr");
      data.columns.forEach((column) => tr.appendChild(cell(row[column])));
      tbody.appendChild(tr);
    });

    table.append(thead, tbody);
    wrap.appendChild(table);
    container.appendChild(wrap);
  }

  document.querySelectorAll(".js-run-query").forEach((button) => {
    button.addEventListener("click", async () => {
      const card = button.closest(".query-card");
      const resultBox = card?.querySelector(".query-result");
      if (!resultBox) return;

      const label = button.innerHTML;
      button.disabled = true;
      button.innerHTML =
        '<span class="spinner-border spinner-border-sm" role="status" aria-hidden="true"></span> Running';
      resultBox.innerHTML = '<div class="query-loading">Running query on MySQL…</div>';

      try {
        const response = await fetch(button.dataset.url, {
          method: "POST",
          headers: { Accept: "application/json" },
        });
        const data = await response.json();
        if (!response.ok) throw new Error(data.error || "The query failed.");
        renderResult(resultBox, data);
      } catch (error) {
        resultBox.innerHTML = `<div class="alert alert-danger mb-0"><i class="bi bi-exclamation-octagon-fill me-2"></i>${error.message}</div>`;
      } finally {
        button.disabled = false;
        button.innerHTML = label;
      }
    });
  });

  // ---- Query library: search and category filter ----
  const search = document.getElementById("querySearch");
  const cards = Array.from(document.querySelectorAll(".query-card"));
  const chips = Array.from(document.querySelectorAll(".category-chips .chip"));
  const countLabel = document.getElementById("queryCount");
  const emptyLibrary = document.getElementById("libraryEmpty");
  let activeCategory = "All";

  function applyFilters() {
    const term = (search?.value || "").trim().toLowerCase();
    let visible = 0;
    cards.forEach((card) => {
      const matchesCategory =
        activeCategory === "All" || card.dataset.category === activeCategory;
      const matchesSearch =
        !term || (card.dataset.search || "").includes(term);
      const show = matchesCategory && matchesSearch;
      card.style.display = show ? "" : "none";
      if (show) visible += 1;
    });
    if (countLabel) {
      countLabel.textContent = `${visible} of ${cards.length} queries`;
    }
    emptyLibrary?.classList.toggle("show", visible === 0);
  }

  chips.forEach((chip) => {
    chip.addEventListener("click", () => {
      chips.forEach((other) => other.classList.remove("active"));
      chip.classList.add("active");
      activeCategory = chip.dataset.category;
      applyFilters();
    });
  });
  search?.addEventListener("input", applyFilters);

  // ---- Chart.js global style ----
  if (window.Chart) {
    Chart.defaults.font.family = "'Inter', system-ui, sans-serif";
    Chart.defaults.font.size = 11;
    Chart.defaults.color = "#64748b";
  }
});
