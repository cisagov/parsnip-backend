(function () {
  const root = document.getElementById("demo-workbench");
  if (!root) {
    return;
  }

  const runnerUrlInput = document.getElementById("demo-runner-url");
  const apiBaseUrlInput = document.getElementById("demo-api-base-url");
  const testFilterInput = document.getElementById("demo-test-filter");
  const testSelect = document.getElementById("demo-test-select");
  const refreshBtn = document.getElementById("demo-refresh-tests");
  const runBtn = document.getElementById("demo-run-selected");
  const clearBtn = document.getElementById("demo-clear-results");
  const summary = document.getElementById("demo-summary");
  const resultsBody = document.getElementById("demo-results-body");
  const outputTitle = document.getElementById("demo-output-title");
  const outputPanel = document.getElementById("demo-output");

  const defaultRunnerUrl = root.dataset.defaultRunnerUrl || "http://127.0.0.1:8765";
  const defaultApiBaseUrl = root.dataset.defaultApiBaseUrl || "http://localhost:5000";

  runnerUrlInput.value = defaultRunnerUrl;
  apiBaseUrlInput.value = defaultApiBaseUrl;

  const history = [];
  let allCatalogItems = [];

  function nowIso() {
    return new Date().toISOString();
  }

  function normalizeUrl(url) {
    return (url || "").trim().replace(/\/$/, "");
  }

  function setSummary(message, kind) {
    summary.textContent = message;
    summary.className = "demo-summary " + (kind || "info");
  }

  function outputText(value) {
    if (value === null || value === undefined) {
      return "";
    }
    if (typeof value === "string") {
      return value;
    }
    try {
      return JSON.stringify(value, null, 2);
    } catch (err) {
      return String(value);
    }
  }

  function clearChildren(node) {
    while (node.firstChild) {
      node.removeChild(node.firstChild);
    }
  }

  function activeFilter() {
    return (testFilterInput.value || "").trim().toLowerCase();
  }

  function filteredItems() {
    const needle = activeFilter();
    if (!needle) {
      return allCatalogItems.slice();
    }
    return allCatalogItems.filter(function (item) {
      const id = String(item.id || "").toLowerCase();
      const label = String(item.label || "").toLowerCase();
      const group = String(item.group || "").toLowerCase();
      return id.includes(needle) || label.includes(needle) || group.includes(needle);
    });
  }

  function renderSelectOptions(items) {
    const previousSelection = testSelect.value;
    clearChildren(testSelect);

    if (!items.length) {
      const option = document.createElement("option");
      option.value = "";
      option.textContent = "No tests discovered";
      testSelect.appendChild(option);
      runBtn.disabled = true;
      return;
    }

    runBtn.disabled = false;
    const grouped = {};
    const orderedGroups = [];

    for (let i = 0; i < items.length; i += 1) {
      const item = items[i];
      const group = item.group || "Other";
      if (!grouped[group]) {
        grouped[group] = [];
        orderedGroups.push(group);
      }
      grouped[group].push(item);
    }

    for (let i = 0; i < orderedGroups.length; i += 1) {
      const groupName = orderedGroups[i];
      const optgroup = document.createElement("optgroup");
      optgroup.label = groupName;

      const entries = grouped[groupName];
      for (let j = 0; j < entries.length; j += 1) {
        const item = entries[j];
        const option = document.createElement("option");
        option.value = item.id;
        option.textContent = item.label;
        optgroup.appendChild(option);
      }

      testSelect.appendChild(optgroup);
    }

    const preferredId = "docs:format_output";
    const hasPrevious = items.some(function (item) {
      return item.id === previousSelection;
    });
    const hasPreferred = items.some(function (item) {
      return item.id === preferredId;
    });

    if (hasPrevious) {
      testSelect.value = previousSelection;
    } else if (hasPreferred) {
      testSelect.value = preferredId;
    }
  }

  function renderOutput(entry) {
    if (!entry) {
      outputTitle.textContent = "Output";
      outputPanel.classList.remove("output-markdown");
      outputPanel.classList.add("output-text");
      outputPanel.textContent = "No run yet.";
      return;
    }

    outputTitle.textContent = entry.label + " (" + entry.status + ")";
    if (entry.outputFormat === "markdown" && entry.outputHtml) {
      outputPanel.classList.remove("output-text");
      outputPanel.classList.add("output-markdown");
      outputPanel.innerHTML = entry.outputHtml;
      return;
    }

    outputPanel.classList.remove("output-markdown");
    outputPanel.classList.add("output-text");
    outputPanel.textContent = entry.output || "(no output)";
  }

  function appendHistoryRow(entry, index) {
    const tr = document.createElement("tr");
    tr.className = entry.ok ? "ok" : "fail";

    const whenTd = document.createElement("td");
    whenTd.textContent = entry.finishedAt;

    const testTd = document.createElement("td");
    testTd.textContent = entry.label;

    const statusTd = document.createElement("td");
    statusTd.textContent = entry.status;

    const durationTd = document.createElement("td");
    durationTd.textContent = entry.durationMs + " ms";

    const codeTd = document.createElement("td");
    codeTd.textContent = String(entry.exitCode);

    tr.appendChild(whenTd);
    tr.appendChild(testTd);
    tr.appendChild(statusTd);
    tr.appendChild(durationTd);
    tr.appendChild(codeTd);

    tr.addEventListener("click", function () {
      renderOutput(history[index]);
    });

    resultsBody.insertBefore(tr, resultsBody.firstChild);
  }

  function clearHistory() {
    history.length = 0;
    clearChildren(resultsBody);
    renderOutput(null);
    setSummary("History cleared.", "info");
  }

  async function fetchJson(url, options) {
    const response = await fetch(url, options || {});
    const text = await response.text();

    let data;
    try {
      data = text ? JSON.parse(text) : {};
    } catch (err) {
      data = { raw: text };
    }

    if (!response.ok) {
      const detail = outputText(data);
      throw new Error("HTTP " + response.status + " from " + url + "\n" + detail);
    }

    return data;
  }

  async function loadTests() {
    const runnerUrl = normalizeUrl(runnerUrlInput.value);
    if (!runnerUrl) {
      setSummary("Runner URL is required.", "fail");
      runBtn.disabled = true;
      return;
    }

    setSummary("Loading test catalog from " + runnerUrl + " ...", "info");
    runBtn.disabled = true;

    try {
      const data = await fetchJson(runnerUrl + "/endpoints");
      const endpoints = Array.isArray(data.endpoints) ? data.endpoints : [];
      allCatalogItems = endpoints;
      renderSelectOptions(filteredItems());

      const count = typeof data.num_endpoints === "number" ? data.num_endpoints : endpoints.length;
      const pytestCount = typeof data.num_pytest_cases === "number" ? data.num_pytest_cases : 0;

      if (data.pytest_collect_error) {
        setSummary(
          "Loaded " +
            count +
            " runs (pytest cases: " +
            pytestCount +
            "). Pytest collection reported an issue; inspect the runner log.",
          "warn"
        );
      } else {
        setSummary("Loaded " + count + " runs (pytest cases: " + pytestCount + ").", "ok");
      }
    } catch (err) {
      runBtn.disabled = true;
      const message = err && err.message ? err.message : String(err);
      setSummary("Failed to load tests: " + message, "fail");
    }
  }

  function selectedLabel() {
    const selected = testSelect.options[testSelect.selectedIndex];
    if (!selected) {
      return "(no selection)";
    }
    return selected.textContent || selected.value;
  }

  async function runSelected() {
    const runnerUrl = normalizeUrl(runnerUrlInput.value);
    const apiBaseUrl = normalizeUrl(apiBaseUrlInput.value);
    const id = testSelect.value;

    if (!runnerUrl) {
      setSummary("Runner URL is required.", "fail");
      return;
    }
    if (!id) {
      setSummary("Pick a test from the selector.", "fail");
      return;
    }

    const label = selectedLabel();
    setSummary("Running " + label + " ...", "info");
    runBtn.disabled = true;

    try {
      const data = await fetchJson(runnerUrl + "/run", {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({
          id: id,
          base_url: apiBaseUrl
        })
      });

      const entry = {
        id: id,
        label: label,
        ok: !!data.ok,
        status: data.ok ? "PASS" : "FAIL",
        exitCode: typeof data.exit_code === "number" ? data.exit_code : -1,
        durationMs: typeof data.duration_ms === "number" ? data.duration_ms : 0,
        startedAt: data.started_at || nowIso(),
        finishedAt: data.finished_at || nowIso(),
        output: outputText(data.output),
        outputFormat: data.output_format || "text",
        outputHtml: typeof data.output_html === "string" ? data.output_html : ""
      };

      history.push(entry);
      appendHistoryRow(entry, history.length - 1);
      renderOutput(entry);
      setSummary(
        "Finished " + label + " with status " + entry.status + " in " + entry.durationMs + " ms.",
        entry.ok ? "ok" : "fail"
      );
    } catch (err) {
      const message = err && err.message ? err.message : String(err);
      setSummary("Run failed: " + message, "fail");
    } finally {
      runBtn.disabled = false;
    }
  }

  refreshBtn.addEventListener("click", function () {
    loadTests();
  });

  runBtn.addEventListener("click", function () {
    runSelected();
  });

  clearBtn.addEventListener("click", function () {
    clearHistory();
  });

  testFilterInput.addEventListener("input", function () {
    renderSelectOptions(filteredItems());
  });

  setSummary("No test run yet.", "info");
  renderOutput(null);
  loadTests();
})();

