(function () {
  "use strict";
  var PAGE = 20;
  var DEBUG = new URLSearchParams(location.search).get("debug") === "1";
  var mobile = window.matchMedia("(max-width: 800px)");

  // ---- localStorage (may be blocked: always wrapped) ----
  function load(k, d) { try { var v = JSON.parse(localStorage.getItem(k)); return v == null ? d : v; } catch (e) { return d; } }
  function save(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { /* ignore */ } }

  var hiddenJobs = new Set(load("sj_hidden_jobs", []));
  var hiddenCos = new Set(load("sj_hidden_companies", []));

  // "New" = added after her previous visit. A new visit starts after 6 hours away.
  var now = Date.now(), seen = load("sj_seen", null), prevVisit = load("sj_prev", null);
  if (seen && now - seen > 6 * 3600 * 1000) { prevVisit = seen; save("sj_prev", prevVisit); }
  save("sj_seen", now);
  var prevDay = prevVisit ? new Date(prevVisit).toLocaleDateString("en-CA") : null;

  var all = [], view = [], shown = 0, sel = -1;
  var f = { remote: false, zone: false, pay: false, types: new Set() };
  var $ = function (id) { return document.getElementById(id); };
  var listEl = $("list"), detailEl = $("detail"), statusEl = $("status"), countEl = $("count");

  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = text;
    return n;
  }

  function ago(d) {
    var p = d.split("-"), t = new Date(+p[0], +p[1] - 1, +p[2]), n = new Date();
    var days = Math.round((new Date(n.getFullYear(), n.getMonth(), n.getDate()) - t) / 864e5);
    if (days <= 0) return "Today";
    if (days === 1) return "Yesterday";
    if (days < 14) return days + " days ago";
    if (days < 60) return Math.round(days / 7) + " weeks ago";
    return t.toLocaleDateString(undefined, { month: "short", day: "numeric" });
  }
  var isNew = function (j) { return prevDay && j.added > prevDay; };

  // ---- filters ----
  function matches(j) {
    if (hiddenJobs.has(j.id) || hiddenCos.has(j.company)) return false;
    if (f.remote && !j.remote) return false;
    if (f.zone && !j.zone) return false;
    if (f.pay && !j.pay) return false;
    if (f.types.size && !f.types.has(j.type)) return false;
    return true;
  }

  function chip(label, pressed, onClick) {
    var b = el("button", "chip", label);
    b.type = "button";
    b.setAttribute("aria-pressed", pressed ? "true" : "false");
    b.addEventListener("click", function () {
      var on = b.getAttribute("aria-pressed") !== "true";
      b.setAttribute("aria-pressed", on ? "true" : "false");
      onClick(on);
      refresh();
    });
    return b;
  }

  function buildChips() {
    var box = $("chips");
    box.appendChild(chip("Remote", false, function (on) { f.remote = on; }));
    box.appendChild(chip("DC area", false, function (on) { f.zone = on; }));
    box.appendChild(chip("Has pay", false, function (on) { f.pay = on; }));
    var order = ["Full-time", "Part-time", "Contract", "Internship", "Fellowship"];
    var present = order.filter(function (t) { return all.some(function (j) { return j.type === t; }); });
    if (present.length > 1) {
      box.appendChild(el("span", "chip-sep"));
      present.forEach(function (t) {
        box.appendChild(chip(t, false, function (on) { on ? f.types.add(t) : f.types.delete(t); }));
      });
    }
  }

  // ---- list ----
  function row(j, i) {
    var r = el("div", "row");
    r.id = "job-" + i;
    r.setAttribute("role", "option");
    r.setAttribute("aria-selected", "false");
    r.appendChild(el("div", "row-title", j.title));
    r.appendChild(el("div", "row-sub", j.company + " · " + j.loc));
    var m = el("div", "meta");
    if (isNew(j)) m.appendChild(el("span", "badge new", "New"));
    if (j.pay) m.appendChild(el("span", "pay", j.pay));
    m.appendChild(el("span", null, ago(j.posted)));
    m.appendChild(el("span", "badge", j.type));
    if (DEBUG) m.appendChild(el("span", null, "score " + j.score));
    r.appendChild(m);
    r.addEventListener("click", function () { select(i, { open: true }); listEl.focus({ preventScroll: true }); });
    return r;
  }

  function more() {
    var end = Math.min(shown + PAGE, view.length);
    var frag = document.createDocumentFragment();
    for (; shown < end; shown++) frag.appendChild(row(view[shown], shown));
    listEl.appendChild(frag);
    if (sel >= 0 && $("job-" + sel)) $("job-" + sel).setAttribute("aria-selected", "true");
  }

  function refresh() {
    view = all.filter(matches);
    listEl.textContent = "";
    shown = 0; sel = -1;
    var nHidden = hiddenJobs.size + hiddenCos.size;
    countEl.textContent = view.length + (view.length === 1 ? " job" : " jobs");
    if (nHidden) {
      var b = el("button", "linkbtn", "Show hidden (" + nHidden + ")");
      b.type = "button";
      b.addEventListener("click", function () {
        hiddenJobs.clear(); hiddenCos.clear();
        save("sj_hidden_jobs", []); save("sj_hidden_companies", []);
        refresh();
      });
      countEl.appendChild(b);
    }
    statusEl.textContent = view.length ? "" : "No jobs match these filters.";
    more();
    if (view.length && !mobile.matches) select(0, {});
    else renderDetail(null);
  }

  function select(i, opt) {
    if (i < 0 || i >= view.length) return;
    while (i >= shown) more();
    if (sel >= 0 && $("job-" + sel)) $("job-" + sel).setAttribute("aria-selected", "false");
    sel = i;
    var r = $("job-" + i);
    r.setAttribute("aria-selected", "true");
    listEl.setAttribute("aria-activedescendant", r.id);
    if (!mobile.matches || !opt.open) r.scrollIntoView({ block: "nearest" });
    renderDetail(view[i]);
    if (mobile.matches && opt.open) openMobile();
  }

  // ---- detail ----
  function safeUrl(u) { return /^https?:\/\//i.test(u) ? u : "#"; }

  function renderDetail(j) {
    detailEl.textContent = "";
    detailEl.scrollTop = 0;
    if (!j) { detailEl.appendChild(el("p", "empty", mobile.matches ? "" : "Pick a job from the list.")); return; }
    var back = el("button", "linkbtn back", "← Back to list");
    back.type = "button";
    back.addEventListener("click", closeMobile);
    detailEl.appendChild(back);
    var h = el("h2", null, j.title);
    h.id = "detail-title"; h.tabIndex = -1;
    detailEl.appendChild(h);
    detailEl.appendChild(el("p", "d-company", j.company));
    var m = el("div", "meta");
    if (isNew(j)) m.appendChild(el("span", "badge new", "New"));
    m.appendChild(el("span", null, j.loc));
    if (j.pay) m.appendChild(el("span", "pay", j.pay));
    m.appendChild(el("span", null, "Posted " + ago(j.posted)));
    m.appendChild(el("span", "badge", j.type));
    detailEl.appendChild(m);
    var a = el("a", "btn", "Apply on the company site ↗");
    a.href = safeUrl(j.url); a.target = "_blank"; a.rel = "noopener noreferrer";
    detailEl.appendChild(a);
    if (j.tags && j.tags.length) {
      detailEl.appendChild(el("h3", null, "Why it matched"));
      var ul = el("ul", "tags");
      j.tags.forEach(function (t) { ul.appendChild(el("li", null, t)); });
      detailEl.appendChild(ul);
    }
    if (j.excerpt) {
      detailEl.appendChild(el("h3", null, "From the posting"));
      var ex = el("div", "excerpt");
      j.excerpt.split("\n").forEach(function (p) { ex.appendChild(el("p", null, p)); });
      detailEl.appendChild(ex);
    }
    var acts = el("div", "actions");
    var hj = el("button", "linkbtn", "Hide this job");
    hj.type = "button";
    hj.addEventListener("click", function () { hide(hiddenJobs, "sj_hidden_jobs", j.id); });
    var hc = el("button", "linkbtn", "Hide this company");
    hc.type = "button";
    hc.addEventListener("click", function () { hide(hiddenCos, "sj_hidden_companies", j.company); });
    acts.appendChild(hj); acts.appendChild(hc);
    detailEl.appendChild(acts);
    if (DEBUG) {
      detailEl.appendChild(el("h3", null, "Score breakdown (debug)"));
      detailEl.appendChild(el("pre", "debug", "score: " + j.score + "\nadded: " + j.added + "\n" + JSON.stringify(j.debug, null, 2)));
    }
  }

  function hide(set, key, val) {
    var keep = sel;
    set.add(val);
    save(key, Array.from(set));
    if (mobile.matches) closeMobile();
    refresh();
    if (!mobile.matches && view.length) select(Math.min(keep, view.length - 1), {});
  }

  // ---- mobile full-screen detail, with working Back button ----
  function openMobile() {
    if (document.body.classList.contains("detail-open")) return;
    document.body.classList.add("detail-open");
    history.pushState({ detail: 1 }, "");
    $("detail-title") && $("detail-title").focus();
  }
  function closeMobile() {
    if (!document.body.classList.contains("detail-open")) return;
    if (history.state && history.state.detail) history.back(); else afterClose();
  }
  function afterClose() {
    document.body.classList.remove("detail-open");
    var r = $("job-" + sel);
    if (r) r.scrollIntoView({ block: "nearest" });
    listEl.focus({ preventScroll: true });
  }
  window.addEventListener("popstate", function () {
    if (document.body.classList.contains("detail-open")) afterClose();
  });

  // ---- keyboard: up/down move, Enter opens Apply ----
  document.addEventListener("keydown", function (e) {
    var t = e.target;
    if (e.key === "Escape" && document.body.classList.contains("detail-open")) { closeMobile(); return; }
    if (t !== listEl && t !== document.body) return;
    if (e.altKey || e.ctrlKey || e.metaKey) return;
    if (e.key === "ArrowDown" || e.key === "ArrowUp") {
      if (document.body.classList.contains("detail-open")) return;
      e.preventDefault();
      select(sel < 0 ? 0 : sel + (e.key === "ArrowDown" ? 1 : -1), {});
    } else if (e.key === "Enter" && sel >= 0) {
      e.preventDefault();
      var u = safeUrl(view[sel].url);
      if (u !== "#") window.open(u, "_blank", "noopener,noreferrer");
    }
  });

  // ---- infinite scroll ----
  if ("IntersectionObserver" in window) {
    var sentinel = $("sentinel");
    var io = new IntersectionObserver(function (en) {
      if (en[0].isIntersecting && shown < view.length) {
        more();
        io.unobserve(sentinel); io.observe(sentinel); // re-check: still in view?
      }
    }, { rootMargin: "600px" });
    io.observe(sentinel);
  }

  // ---- go ----
  statusEl.textContent = "Loading jobs…";
  fetch("jobs.json")
    .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
    .then(function (data) {
      all = data.jobs;
      var gen = new Date(data.generated);
      if (!isNaN(gen)) {
        var u = document.getElementById("updated");
        u.textContent = "Updated " + gen.toLocaleDateString("en-US", { month: "short", day: "numeric", year: "numeric" });
        u.title = gen.toLocaleString();
      }
      statusEl.textContent = "";
      buildChips();
      refresh();
    })
    .catch(function () {
      countEl.textContent = "";
      statusEl.textContent = "Could not load the job list. Please refresh the page in a minute.";
    });
})();
