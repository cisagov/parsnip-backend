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
