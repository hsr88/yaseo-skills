// Diagnostic samples in one test document. No page text or form contents.
(() => {
  const state = {};
  const readNode = node => {
    if (!node || !node.localName) return "";
    const safe = s => /^[a-z][a-z0-9_-]{0,40}$/i.test(s || "");
    const cls = Array.from(node.classList || []).filter(safe).slice(0, 2);
    return node.localName + (cls.length ? "." + cls.join(".") : "");
  };
  let best = 0, burst = 0, start = 0, last = -Infinity, largest = 0, moved = "";
  let latestPaint = null;
  const supported = PerformanceObserver.supportedEntryTypes;
  function listen(type, process, options = {}) {
    if (!supported.includes(type)) return;
    new PerformanceObserver(list => {
      for (const e of list.getEntries()) process(e);
    }).observe({type, buffered: true, ...options});
  }
  listen("largest-contentful-paint", e => {
    latestPaint = e;
    state.lcp_ms = e.startTime;
    state.element = readNode(e.element);
    state.loading = e.element?.getAttribute("loading");
    state.priority = e.element?.getAttribute("fetchpriority");
  });
  if (supported.includes("layout-shift")) state.cls = 0;
  listen("layout-shift", e => {
    if (e.hadRecentInput) return;
    const t = e.startTime;
    if (t - last >= 1000 || t - start >= 5000) {
      start = t;
      burst = 0;
      largest = 0;
      moved = "";
    }
    last = t;
    burst += e.value;
    if (e.value > largest) {
      largest = e.value;
      moved = readNode(e.sources?.[0]?.node);
    }
    if (burst > best) {
      best = burst;
      state.cls = best;
      state.shifted = moved;
    }
  });
  listen("longtask", e => {
    state.longest_task_ms = Math.max(state.longest_task_ms || 0, e.duration);
  });
  listen("event", e => {
    if (!e.interactionId || !["pointerdown","pointerup","click"].includes(e.name)) return;
    if (e.duration <= (state.interaction_ms || 0)) return;
    state.interaction_ms = e.duration;
    state.event = e.name;
    state.interaction_target = readNode(e.target);
  }, {durationThreshold: 16});
  window.__yaSeoReport = () => {
    const nav = performance.getEntriesByType("navigation")[0];
    if (nav && nav.responseStart > 0) state.ttfb_ms = nav.responseStart;
    const res = latestPaint?.url && performance.getEntriesByName(latestPaint.url, "resource")[0];
    if (res && nav && nav.responseStart > 0 && res.responseEnd >= res.startTime &&
        res.responseEnd <= state.lcp_ms && res.responseEnd >= nav.responseStart) {
      const t = nav.responseStart;
      const request = Math.max(t, res.startTime);
      state.breakdown_ms = [t, request-t, res.responseEnd-request, state.lcp_ms-res.responseEnd];
    }
    return {...state};
  };
})();
