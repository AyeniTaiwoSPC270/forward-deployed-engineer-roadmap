/* Renders the course index from window.FDE (data.js). No dependencies. */

(function () {
  "use strict";

  var data = window.FDE;
  if (!data) {
    document.getElementById("terms").innerHTML =
      '<p class="empty">No data. Run <code>python tools/make_site.py</code>.</p>';
    return;
  }

  var byCode = {};
  data.courses.forEach(function (course) { byCode[course.code] = course; });

  var written = data.courses.filter(function (c) { return c.built; }).length;
  document.getElementById("bar").style.width =
    Math.round((written / data.programme.courses) * 100) + "%";
  document.getElementById("count").textContent =
    written + " of " + data.programme.courses + " written · " +
    data.courses.reduce(function (sum, c) { return sum + c.chapters; }, 0) + " chapters";

  function card(course) {
    var cls = "card" + (course.built ? "" : " pending");
    var meta = course.built
      ? course.chapters + " chapters · " + course.labs + " labs · " + course.embedded + "/" + course.videos + " videos ready"
      : "not written yet";
    return '<a class="' + cls + '" href="course.html#' + course.code + '">' +
      '<div class="code">' + course.code + ' · ' + course.weeks + '</div>' +
      "<h3>" + escapeHtml(course.short) + "</h3>" +
      '<div class="meta">' +
        (course.built ? '<span class="tag ok">book</span>' : '<span class="tag">planned</span>') +
        escapeHtml(meta) +
      "</div></a>";
  }

  function escapeHtml(text) {
    return String(text).replace(/[&<>"]/g, function (ch) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[ch];
    });
  }

  function render(query) {
    var q = (query || "").trim().toLowerCase();
    var html = "";
    data.terms.forEach(function (term) {
      var list = term.courses.map(function (code) { return byCode[code]; }).filter(Boolean);
      var shown = list.filter(function (course) {
        if (!q) return true;
        return (course.code + " " + course.title + " " + course.short + " " + term.name)
          .toLowerCase().indexOf(q) !== -1;
      });
      if (!shown.length) return;
      var done = shown.filter(function (c) { return c.built; }).length;
      html += "<h2 class=\"term\">Term " + term.n + " — " + escapeHtml(term.name) +
        "<small>weeks " + term.weeks + " · " + done + " of " + shown.length + " written</small></h2>" +
        '<div class="grid">' + shown.map(card).join("") + "</div>";
    });
    document.getElementById("terms").innerHTML = html ||
      '<p class="empty">No course matches that filter.</p>';
  }

  document.getElementById("filter").addEventListener("input", function (event) {
    render(event.target.value);
  });

  render("");
}());
