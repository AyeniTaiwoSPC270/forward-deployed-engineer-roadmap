/* One course page. Reads ?course=FDE-400 or #FDE-400 from data.js. */

(function () {
  "use strict";

  var data = window.FDE;
  var root = document.getElementById("chapters");
  if (!data) {
    root.innerHTML = '<p class="empty">No data. Run <code>python tools/make_site.py</code>.</p>';
    return;
  }

  var hash = (location.hash || "").replace("#", "").toUpperCase();
  var query = new URLSearchParams(location.search).get("course");
  var code = (query || hash || "FDE-100").toUpperCase();
  var course = data.courses.filter(function (c) { return c.code === code; })[0];

  if (!course) {
    document.getElementById("title").textContent = code + " is not written yet";
    document.getElementById("lede").textContent =
      "This course has no book on disk yet. The programme map still schedules it: see PROGRAMME.md.";
    return;
  }

  document.title = course.code + " " + course.short;
  document.getElementById("title").textContent = course.code + " — " + course.title;
  document.getElementById("lede").textContent =
    (course.lede || "") + " Term " + course.term + ", weeks " + course.weeks + ".";

  var labels = { book: "Book", labs: "Labs", exams: "Exam", answers: "Answers", pack: "Whole course, one file" };
  var files = Object.keys(course.files || {});
  document.getElementById("files").innerHTML = files.length
    ? files.map(function (key) {
        return '<a href="' + course.files[key] + '">' + (labels[key] || key) + " (PDF)</a>";
      }).join("")
    : '<span class="empty">No PDFs built yet.</span>';

  function escapeHtml(text) {
    return String(text).replace(/[&<>"]/g, function (ch) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[ch];
    });
  }

  function videoCard(video) {
    if (!video.video_id) {
      return '<div class="video"><div class="body">' +
        "<strong>" + escapeHtml(video.title) + "</strong>" +
        (video.note ? escapeHtml(video.note) + "<br>" : "") +
        '<a href="' + escapeHtml(video.search) + '" target="_blank" rel="noopener">Find on YouTube ↗</a>' +
        "</div></div>";
    }
    var id = encodeURIComponent(video.video_id);
    return '<div class="video" data-id="' + id + '">' +
      '<div class="frame" role="button" tabindex="0" aria-label="Play ' + escapeHtml(video.title) + '">' +
        '<img loading="lazy" alt="" src="https://i.ytimg.com/vi/' + id + '/hqdefault.jpg">' +
        '<div class="play">▶</div>' +
      "</div>" +
      '<div class="body"><strong>' + escapeHtml(video.title) + "</strong>" +
        (video.note ? escapeHtml(video.note) : "") +
      "</div></div>";
  }

  var html = "";
  course.parts.forEach(function (part) {
    html += "<h2 class=\"term\">" + escapeHtml(part.kicker) + " — " + escapeHtml(part.title) + "</h2>";
    if (part.blurb) html += '<p class="meta">' + escapeHtml(part.blurb) + "</p>";
    part.chapters.forEach(function (chapter) {
      html += '<div class="chapter">' +
        '<div class="kicker">' + escapeHtml(chapter.kicker) + "</div>" +
        "<h4>" + escapeHtml(chapter.title) + "</h4>" +
        (chapter.videos.length
          ? '<div class="videos">' + chapter.videos.map(videoCard).join("") + "</div>"
          : '<p class="empty">No video set for this chapter yet.</p>') +
        "</div>";
    });
  });
  root.innerHTML = html;

  // Click to load: no third-party request until the learner asks for the video.
  root.addEventListener("click", function (event) {
    var frame = event.target.closest(".frame");
    if (!frame) return;
    var card = frame.closest(".video");
    var id = card.getAttribute("data-id");
    card.innerHTML = '<iframe src="https://www.youtube-nocookie.com/embed/' + id +
      '?autoplay=1&rel=0" title="Video" allow="accelerometer; autoplay; clipboard-write; ' +
      'encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe>';
  });

  root.addEventListener("keydown", function (event) {
    if (event.key !== "Enter" && event.key !== " ") return;
    var frame = event.target.closest(".frame");
    if (frame) { event.preventDefault(); frame.click(); }
  });
}());
