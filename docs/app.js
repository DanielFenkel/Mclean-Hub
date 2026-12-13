// McLean Packaging Industry Information Hub
// Reads the JSON data files and builds the home page (index.html) or the
// browse page (browse.html). Everything runs in the browser; no server needed.

const $ = (id) => document.getElementById(id);
const PAGE = document.body.dataset.page;
const params = new URLSearchParams(location.search);
const PER_SECTION = 3;      // stories per topic on the home page
const PAGE_SIZE = 20;       // stories shown at a time on the browse page

const ICONS = {
  "M&A and deals": "🤝",
  "Disruptions": "⚠️",
  "Financials and earnings": "📈",
  "People and facilities": "🏭",
  "Innovation and new products": "💡",
  "Regulation and sustainability": "♻️",
  "Other": "📰",
};
const BLURBS = {
  "M&A and deals": "Acquisitions, mergers, divestitures and investments",
  "Disruptions": "Closures, tariffs, layoffs, price moves and shortages",
  "Financials and earnings": "Results, guidance and financial news",
  "People and facilities": "Leadership changes, new plants and expansions",
  "Innovation and new products": "Launches, new materials and technology",
  "Regulation and sustainability": "EPR, PFAS, recycling rules and sustainability",
  "Other": "General industry news and trends",
};

// ---------- helpers ----------------------------------------------------------

async function loadJSON(path) {
  const response = await fetch(path, { cache: "no-cache" });
  if (!response.ok) throw new Error(`Could not load ${path}`);
  return response.json();
}

function el(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

function formatDay(isoDay, opts = { month: "short", day: "numeric" }) {
  const [y, m, d] = isoDay.split("-").map(Number);
  return new Date(y, m - 1, d).toLocaleDateString(undefined, opts);
}

function browseLink(extra) {
  const p = new URLSearchParams();
  const day = $("day")?.value;
  if (day && day !== state.latestDay) p.set("day", day);
  for (const [k, v] of Object.entries(extra)) if (v) p.set(k, v);
  return "browse.html" + (p.toString() ? "?" + p : "");
}

function countBy(articles, getter) {
  const counts = new Map();
  for (const a of articles) for (const v of [].concat(getter(a))) counts.set(v, (counts.get(v) || 0) + 1);
  return counts;
}

function animateCount(node, target) {
  if (matchMedia("(prefers-reduced-motion: reduce)").matches || target < 5) { node.textContent = target; return; }
  const start = performance.now();
  const step = (t) => {
    const p = Math.min(1, (t - start) / 700);
    node.textContent = Math.round(target * (1 - Math.pow(1 - p, 3)));
    if (p < 1) requestAnimationFrame(step);
  };
  requestAnimationFrame(step);
}

function reveal(node, delay = 0) {
  node.classList.add("reveal");
  node.style.animationDelay = `${delay}ms`;
  return node;
}

const state = { index: null, data: null, latestDay: null, shown: 0, matches: [] };

async function setupDays() {
  state.index = await loadJSON("data/index.json");
  state.latestDay = state.index.days[0];
  const updated = new Date(state.index.last_updated);
  $("updated").textContent = "Last updated " + updated.toLocaleString(undefined, {
    weekday: "long", month: "long", day: "numeric", hour: "numeric", minute: "2-digit",
  });
  const daySelect = $("day");
  state.index.days.forEach((day, i) => daySelect.add(new Option(
    i === 0 ? `Today · ${formatDay(day)}` : formatDay(day, { weekday: "short", month: "short", day: "numeric" }), day)));
  const wanted = params.get("day");
  if (wanted && state.index.days.includes(wanted)) daySelect.value = wanted;
}

async function loadDay() {
  state.data = await loadJSON(`data/archive/${$("day").value}.json`);
  state.data.articles.forEach((a) => (a.continent = a.continent || "Not specified"));
}

function showError(err) {
  console.error(err);
  $("updated").textContent = "Sorry, the news could not be loaded right now.";
}

// ---------- home page --------------------------------------------------------

function renderHome() {
  const { articles, categories } = state.data;

  // Summary tiles
  const stats = $("stats");
  stats.replaceChildren();
  const newCount = articles.filter((a) => a.new).length;
  const catCount = countBy(articles, (a) => a.categories);
  [
    { n: articles.length, lbl: `stories, last ${state.data.days_back} days`, href: browseLink({}) },
    { n: newCount, lbl: "new today", href: browseLink({ new: "1" }) },
    { n: catCount.get("M&A and deals") || 0, lbl: "deals & M&A", href: browseLink({ cat: "M&A and deals" }) },
    { n: catCount.get("Disruptions") || 0, lbl: "disruptions", href: browseLink({ cat: "Disruptions" }) },
  ].forEach((s, i) => {
    const a = el("a", "stat");
    a.href = s.href;
    const num = el("div", "num", "0");
    a.append(num, el("div", "lbl", s.lbl));
    stats.append(reveal(a, i * 60));
    animateCount(num, s.n);
  });

  // Region and segment chips
  const fillChips = (rowId, key, counts, skip) => {
    const row = $(rowId);
    row.querySelectorAll(".chip").forEach((c) => c.remove());
    [...counts.entries()]
      .filter(([name, n]) => n > 0 && !skip.includes(name))
      .sort((a, b) => b[1] - a[1])
      .forEach(([name, n]) => {
        const c = el("a", "chip", name);
        c.href = browseLink({ [key]: name });
        c.append(el("b", "", String(n)));
        row.append(c);
      });
  };
  fillChips("continentChips", "continent", countBy(articles, (a) => a.continent), ["Not specified"]);
  fillChips("segmentChips", "segment", countBy(articles, (a) => a.segments), ["Other"]);

  // One card per topic with its 3 most recent stories
  const sections = $("sections");
  sections.replaceChildren();
  categories.forEach((cat, i) => {
    const inCat = articles.filter((a) => a.categories.includes(cat));
    if (!inCat.length) return;
    const box = el("section", "section");
    const head = el("div", "section-head");
    head.append(el("div", "icon", ICONS[cat] || "📰"));
    const titles = el("div");
    titles.append(el("h2", "", cat), el("div", "sub", BLURBS[cat] || ""));
    head.append(titles);
    box.append(head);

    const list = el("ul", "mini");
    inCat.slice(0, PER_SECTION).forEach((a) => {
      const li = el("li");
      const link = el("a", "story");
      link.href = a.link;
      link.target = "_blank";
      link.rel = "noopener";
      const t = el("span", "t");
      if (a.new) t.append(el("span", "badge", "NEW"));
      t.append(a.title);
      link.append(t, el("span", "m", `${a.sources[0]}${a.sources.length > 1 ? ` +${a.sources.length - 1}` : ""} · ${formatDay(a.date)}`));
      li.append(link);
      list.append(li);
    });
    box.append(list);

    const more = el("a", "see-more", `See all ${inCat.length} ${inCat.length === 1 ? "story" : "stories"} →`);
    more.href = browseLink({ cat });
    box.append(more);
    sections.append(reveal(box, (i % 3) * 80));
  });
}

async function startHome() {
  try {
    await setupDays();
    await loadDay();
    renderHome();
  } catch (err) { showError(err); return; }
  $("day").addEventListener("change", async () => { await loadDay(); renderHome(); });
  $("searchForm").addEventListener("submit", (e) => {
    e.preventDefault();
    location.href = browseLink({ q: $("search").value.trim() });
  });
}

// ---------- browse page ------------------------------------------------------

function fillSelect(select, values) {
  while (select.options.length > 1) select.remove(1);
  values.forEach((v) => select.add(new Option(v, v)));
}

function currentFilters() {
  return {
    cat: $("category").value,
    segment: $("segment").value,
    continent: $("continent").value,
    company: $("company").value,
    q: $("search").value.trim(),
    new: $("newOnly").checked ? "1" : "",
  };
}

function matches(a, f) {
  if (f.cat && !a.categories.includes(f.cat)) return false;
  if (f.segment && !a.segments.includes(f.segment)) return false;
  if (f.continent && a.continent !== f.continent) return false;
  if (f.company && !a.companies.includes(f.company)) return false;
  if (f.new && !a.new) return false;
  if (f.q) {
    const hay = [a.title, a.snippet, a.sources.join(" "), a.companies.join(" "), a.continent].join(" ").toLowerCase();
    if (!f.q.toLowerCase().split(/\s+/).every((w) => hay.includes(w))) return false;
  }
  return true;
}

function tagButton(text, kind, selectId) {
  const t = el("button", `tag ${kind}`, text);
  t.type = "button";
  t.addEventListener("click", () => {
    $(selectId).value = text;
    renderBrowse();
    window.scrollTo({ top: 0, behavior: "smooth" });
  });
  return t;
}

function storyCard(a) {
  const c = el("article", "card");
  const h = el("h3");
  if (a.new) h.append(el("span", "badge", "NEW"));
  const link = el("a", "", a.title);
  link.href = a.link;
  link.target = "_blank";
  link.rel = "noopener";
  h.append(link);
  c.append(h, el("div", "meta", `${a.sources.join(", ")} · ${formatDay(a.date, { month: "short", day: "numeric", year: "numeric" })}`));
  if (a.snippet) c.append(el("p", "snippet", a.snippet));
  const tags = el("div", "tags");
  a.categories.filter((x) => x !== "Other").forEach((x) => tags.append(tagButton(x, "cat", "category")));
  a.segments.filter((x) => x !== "Other").forEach((x) => tags.append(tagButton(x, "seg", "segment")));
  if (a.continent !== "Not specified") tags.append(tagButton(a.continent, "geo", "continent"));
  a.companies.forEach((x) => tags.append(tagButton(x, "co", "company")));
  if (tags.childElementCount) c.append(tags);
  return c;
}

function showMore() {
  const results = $("results");
  const next = state.matches.slice(state.shown, state.shown + PAGE_SIZE);
  next.forEach((a, i) => results.append(reveal(storyCard(a), Math.min(i, 6) * 40)));
  state.shown += next.length;
  const left = state.matches.length - state.shown;
  $("loadMore").hidden = left <= 0;
  $("loadMore").textContent = `Show ${Math.min(left, PAGE_SIZE)} more stories`;
}

function renderBrowse() {
  const f = currentFilters();

  // Keep the address bar in sync so a filtered view can be bookmarked or shared.
  const p = new URLSearchParams();
  if ($("day").value !== state.latestDay) p.set("day", $("day").value);
  Object.entries(f).forEach(([k, v]) => v && p.set(k, v));
  history.replaceState(null, "", "browse.html" + (p.toString() ? "?" + p : ""));

  const title = f.cat || (f.new ? "New today" : f.continent || f.segment || f.company || (f.q ? `Search: “${f.q}”` : "All stories"));
  $("pageTitle").textContent = title;
  document.title = `${title} · McLean Packaging Industry Information Hub`;
  const active = Object.values(f).filter(Boolean).length;
  $("activeCount").textContent = active ? `${active} active` : "";

  state.matches = state.data.articles.filter((a) => matches(a, f));
  state.shown = 0;
  $("results").replaceChildren();
  $("count").textContent = `${state.matches.length} ${state.matches.length === 1 ? "story" : "stories"}` +
    ` · newest first · from ${formatDay($("day").value, { month: "long", day: "numeric" })}'s digest`;
  if (!state.matches.length) {
    $("results").append(el("div", "empty", "No stories match these filters. Try clearing one."));
    $("loadMore").hidden = true;
    return;
  }
  showMore();
}

function fillBrowseFilters() {
  const d = state.data;
  fillSelect($("category"), d.categories);
  fillSelect($("segment"), d.segments);
  fillSelect($("continent"), d.continents || ["North America", "South America", "Europe", "Asia", "Africa", "Multi", "Not specified"]);
  fillSelect($("company"), [...new Set(d.articles.flatMap((a) => a.companies))].sort((a, b) => a.localeCompare(b)));
}

async function startBrowse() {
  try {
    await setupDays();
    await loadDay();
  } catch (err) { showError(err); return; }
  fillBrowseFilters();
  const setIfPresent = (id, value) => {
    if (!value) return;
    if (![...$(id).options].some((o) => o.value === value)) $(id).add(new Option(value, value));
    $(id).value = value;
  };
  setIfPresent("category", params.get("cat"));
  setIfPresent("segment", params.get("segment"));
  setIfPresent("continent", params.get("continent"));
  setIfPresent("company", params.get("company"));
  $("search").value = params.get("q") || "";
  $("newOnly").checked = params.get("new") === "1";
  if (window.innerWidth < 600) $("filters").open = false;   // keep phones uncluttered
  renderBrowse();

  $("day").addEventListener("change", async () => {
    const keep = currentFilters();
    await loadDay();
    fillBrowseFilters();
    setIfPresent("category", keep.cat);
    setIfPresent("segment", keep.segment);
    setIfPresent("continent", keep.continent);
    setIfPresent("company", keep.company);
    renderBrowse();
  });
  ["category", "segment", "continent", "company", "newOnly"].forEach((id) => $(id).addEventListener("change", renderBrowse));
  let timer;
  $("search").addEventListener("input", () => { clearTimeout(timer); timer = setTimeout(renderBrowse, 200); });
  $("loadMore").addEventListener("click", showMore);
  $("reset").addEventListener("click", () => {
    ["category", "segment", "continent", "company"].forEach((id) => ($(id).value = ""));
    $("search").value = "";
    $("newOnly").checked = false;
    renderBrowse();
  });
}

if (PAGE === "home") startHome();
else startBrowse();
