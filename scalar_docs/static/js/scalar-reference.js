(function () {
  const root = document.getElementById("scalar-reference");
  if (!root) {
    return;
  }

  const openApiUrl = root.dataset.openapiUrl || "/openapi.json";
  const apiBaseUrl = root.dataset.apiBaseUrl || "http://localhost:5000";

  if (!window.Scalar || typeof window.Scalar.createApiReference !== "function") {
    root.innerHTML =
      "<p>Failed to load Scalar runtime. Check network access for jsdelivr.</p>";
    return;
  }

  const currentUrl = new URL(window.location.href);
  const originalReplaceState = window.history.replaceState.bind(window.history);
  let lastHashUpdateMs = 0;

  function isScalarScrollHash(hash) {
    return (
      hash.startsWith("#description/") ||
      hash.startsWith("#operation/") ||
      hash.startsWith("#tag/")
    );
  }

  // Scalar updates hash while scrolling. Throttle those updates to reduce
  // address-bar churn and improve scroll smoothness.
  window.history.replaceState = function (state, title, url) {
    if (typeof url === "string") {
      try {
        const next = new URL(url, window.location.href);
        const isSamePage =
          next.origin === currentUrl.origin &&
          next.pathname === currentUrl.pathname &&
          next.search === currentUrl.search;
        if (isSamePage && isScalarScrollHash(next.hash)) {
          const now = Date.now();
          if (now - lastHashUpdateMs < 250) {
            return;
          }
          lastHashUpdateMs = now;
        }
      } catch (_err) {
        // Ignore parse failures and fall through to default behavior.
      }
    }
    return originalReplaceState(state, title, url);
  };

  window.Scalar.createApiReference("#scalar-reference", {
    url: openApiUrl,
    layout: "modern",
    theme: "deepSpace",
    darkMode: true,
    forceDarkModeState: "dark",
    hideDarkModeToggle: true,
    withDefaultFonts: true,
    searchHotKey: "k",
    defaultOpenAllTags: false,
    agent: {
      disabled: true
    },
    servers: [
      {
        url: apiBaseUrl,
        description: "Parsnip Backend API"
      }
    ],
    metaData: {
      title: "Parsnip Backend API",
      description: "Protocol parser configuration API with prefilled Try-It examples."
    }
  });
})();
