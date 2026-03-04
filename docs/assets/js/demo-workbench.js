(function () {
  const root = document.getElementById("demo-workbench");
  if (!root) {
    return;
  }

  const baseUrlInput = document.getElementById("demo-api-base-url");
  const readOnlyBtn = document.getElementById("demo-run-readonly");
  const writeBtn = document.getElementById("demo-run-write");
  const clearBtn = document.getElementById("demo-clear-results");
  const summary = document.getElementById("demo-summary");
  const tbody = document.getElementById("demo-results-body");

  function nowIso() {
    return new Date().toISOString();
  }

  function setSummary(message, kind) {
    summary.textContent = message;
    summary.className = "demo-summary " + (kind || "info");
  }

  function clearRows() {
    while (tbody.firstChild) {
      tbody.removeChild(tbody.firstChild);
    }
  }

  function appendRow(result) {
    const tr = document.createElement("tr");
    tr.className = result.ok ? "ok" : "fail";

    const nameTd = document.createElement("td");
    nameTd.textContent = result.name;

    const statusTd = document.createElement("td");
    statusTd.textContent = result.status;

    const timeTd = document.createElement("td");
    timeTd.textContent = result.ms + " ms";

    const detailsTd = document.createElement("td");
    detailsTd.textContent = result.details;

    tr.appendChild(nameTd);
    tr.appendChild(statusTd);
    tr.appendChild(timeTd);
    tr.appendChild(detailsTd);
    tbody.appendChild(tr);
  }

  async function fetchJson(baseUrl, path, options) {
    const controller = new AbortController();
    const timeoutMs = 12000;
    const timeout = setTimeout(function () {
      controller.abort();
    }, timeoutMs);

    try {
      const response = await fetch(baseUrl + path, {
        method: (options && options.method) || "GET",
        headers: {
          "Content-Type": "application/json"
        },
        body: options && options.body ? JSON.stringify(options.body) : undefined,
        signal: controller.signal
      });

      let data = null;
      const contentType = response.headers.get("content-type") || "";
      if (contentType.indexOf("application/json") >= 0) {
        data = await response.json();
      } else {
        data = await response.text();
      }

      return {
        status: response.status,
        data: data
      };
    } finally {
      clearTimeout(timeout);
    }
  }

  function normalizeBaseUrl() {
    const raw = (baseUrlInput.value || "").trim();
    return raw.replace(/\/$/, "");
  }

  async function runChecks(checks, startedLabel) {
    clearRows();
    setSummary(startedLabel + " started at " + nowIso(), "info");

    let passed = 0;
    for (let i = 0; i < checks.length; i += 1) {
      const check = checks[i];
      const start = performance.now();
      try {
        const result = await check();
        const ms = Math.round(performance.now() - start);
        const row = {
          name: result.name,
          ok: !!result.ok,
          status: result.ok ? "PASS" : "FAIL",
          ms: ms,
          details: result.details
        };
        if (row.ok) {
          passed += 1;
        }
        appendRow(row);
      } catch (err) {
        const ms = Math.round(performance.now() - start);
        const message = err && err.message ? err.message : String(err);
        appendRow({
          name: check.label,
          ok: false,
          status: "FAIL",
          ms: ms,
          details: message
        });
      }
    }

    const failed = checks.length - passed;
    const level = failed === 0 ? "ok" : "fail";
    setSummary(
      startedLabel + " finished: " + passed + " passed, " + failed + " failed",
      level
    );
  }

  function readOnlyChecks(baseUrl) {
    return [
      {
        label: "GET /health",
        run: async function () {
          const res = await fetchJson(baseUrl, "/health");
          const ok = res.status === 200 && res.data && res.data.status === "ok";
          return {
            name: "GET /health",
            ok: ok,
            details: ok ? "status=ok" : "unexpected response"
          };
        }
      },
      {
        label: "GET /",
        run: async function () {
          const res = await fetchJson(baseUrl, "/");
          const ok = res.status === 200 && res.data && Array.isArray(res.data.try);
          return {
            name: "GET /",
            ok: ok,
            details: ok ? "index payload shape is valid" : "missing message/try fields"
          };
        }
      },
      {
        label: "GET /parsers",
        run: async function () {
          const res = await fetchJson(baseUrl, "/parsers");
          const ok = res.status === 200 && typeof res.data.num_parsers === "number" && Array.isArray(res.data.parsers);
          return {
            name: "GET /parsers",
            ok: ok,
            details: ok ? "num_parsers + parsers[]" : "invalid list envelope"
          };
        }
      },
      {
        label: "GET /enums",
        run: async function () {
          const res = await fetchJson(baseUrl, "/enums");
          const ok = res.status === 200 && typeof res.data.num_enums === "number" && Array.isArray(res.data.enums);
          return {
            name: "GET /enums",
            ok: ok,
            details: ok ? "num_enums + enums[]" : "invalid list envelope"
          };
        }
      },
      {
        label: "GET /bitfields",
        run: async function () {
          const res = await fetchJson(baseUrl, "/bitfields");
          const ok = res.status === 200 && typeof res.data.num_bitfields === "number" && Array.isArray(res.data.bitfields);
          return {
            name: "GET /bitfields",
            ok: ok,
            details: ok ? "num_bitfields + bitfields[]" : "invalid list envelope"
          };
        }
      },
      {
        label: "GET /objects",
        run: async function () {
          const res = await fetchJson(baseUrl, "/objects");
          const ok = res.status === 200 && typeof res.data.num_objects === "number" && Array.isArray(res.data.objects);
          return {
            name: "GET /objects",
            ok: ok,
            details: ok ? "num_objects + objects[]" : "invalid list envelope"
          };
        }
      },
      {
        label: "GET /switches",
        run: async function () {
          const res = await fetchJson(baseUrl, "/switches");
          const ok = res.status === 200 && typeof res.data.num_switches === "number" && Array.isArray(res.data.switches);
          return {
            name: "GET /switches",
            ok: ok,
            details: ok ? "num_switches + switches[]" : "invalid list envelope"
          };
        }
      },
      {
        label: "GET /dependencies",
        run: async function () {
          const res = await fetchJson(baseUrl, "/dependencies");
          const ok = res.status === 200 && typeof res.data.num_dependencies === "number" && Array.isArray(res.data.dependencies);
          return {
            name: "GET /dependencies",
            ok: ok,
            details: ok ? "num_dependencies + dependencies[]" : "invalid list envelope"
          };
        }
      }
    ].map(function (entry) {
      return {
        label: entry.label,
        execute: entry.run
      };
    });
  }

  function writeChecks(baseUrl) {
    const parserName = "DocsSmoke_" + Date.now();
    let parserCreated = false;

    return [
      {
        label: "POST /parsers",
        execute: async function () {
          const res = await fetchJson(baseUrl, "/parsers", {
            method: "POST",
            body: { parser_name: parserName }
          });
          const ok = res.status === 201 && typeof res.data.parser_id === "number";
          parserCreated = ok;
          return {
            name: "POST /parsers",
            ok: ok,
            details: ok ? "created " + parserName : "create failed"
          };
        }
      },
      {
        label: "GET /parsers/<name>",
        execute: async function () {
          const res = await fetchJson(baseUrl, "/parsers/" + encodeURIComponent(parserName));
          const ok = res.status === 200 && res.data && res.data.parser_name === parserName;
          return {
            name: "GET /parsers/<name>",
            ok: ok,
            details: ok ? "retrieved created parser" : "missing parser"
          };
        }
      },
      {
        label: "DELETE /parsers/<name>",
        execute: async function () {
          const res = await fetchJson(baseUrl, "/parsers/" + encodeURIComponent(parserName), {
            method: "DELETE"
          });
          const ok = res.status === 204;
          parserCreated = false;
          return {
            name: "DELETE /parsers/<name>",
            ok: ok,
            details: ok ? "deleted " + parserName : "delete failed"
          };
        }
      },
      {
        label: "Cleanup check",
        execute: async function () {
          if (!parserCreated) {
            return {
              name: "Cleanup check",
              ok: true,
              details: "no extra cleanup needed"
            };
          }
          const res = await fetchJson(baseUrl, "/parsers/" + encodeURIComponent(parserName), {
            method: "DELETE"
          });
          const ok = res.status === 204 || res.status === 404;
          return {
            name: "Cleanup check",
            ok: ok,
            details: ok ? "cleanup applied" : "cleanup failed"
          };
        }
      }
    ];
  }

  async function executeReadOnly() {
    const baseUrl = normalizeBaseUrl();
    const checks = readOnlyChecks(baseUrl).map(function (item) {
      const fn = item.execute;
      fn.label = item.label;
      return fn;
    });
    await runChecks(checks, "Read-only smoke test");
  }

  async function executeWrite() {
    const baseUrl = normalizeBaseUrl();
    const checks = writeChecks(baseUrl).map(function (item) {
      const fn = item.execute;
      fn.label = item.label;
      return fn;
    });
    await runChecks(checks, "Create/delete smoke test");
  }

  readOnlyBtn.addEventListener("click", function () {
    executeReadOnly().catch(function (err) {
      const message = err && err.message ? err.message : String(err);
      setSummary("Read-only smoke test crashed: " + message, "fail");
    });
  });

  writeBtn.addEventListener("click", function () {
    executeWrite().catch(function (err) {
      const message = err && err.message ? err.message : String(err);
      setSummary("Create/delete smoke test crashed: " + message, "fail");
    });
  });

  clearBtn.addEventListener("click", function () {
    clearRows();
    setSummary("No test run yet.", "info");
  });

  setSummary("No test run yet.", "info");
})();
