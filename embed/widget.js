/* AppPriceDB cost widget — reads our public JSON and renders a table.
   Usage: <div class="apppricedb-widget" data-app="gorgias"></div>
          <script src="https://apppricedb.com/embed/widget.js" async></script>
   Data: AppPriceDB (apppricedb.com), CC BY 4.0. */
(function () {
  "use strict";
  var DATA = "https://apppricedb.com/data/apps.json";
  var cache = null;

  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }

  function render(box, slug, app, checked) {
    var rows = (app.plans || []).map(function (p) {
      return "<tr><td><strong>" + esc(p.name) + "</strong></td><td>" + esc(p.price) +
             "</td><td>" + esc(p.includes) + "</td></tr>";
    }).join("");
    box.innerHTML =
      '<table style="width:100%;border-collapse:collapse;font:14px/1.5 system-ui,sans-serif">' +
      '<caption style="text-align:left;font-weight:600;padding:0 0 6px">' + esc(app.name) +
      " pricing &mdash; billed by " + esc(app.billing_unit) + "</caption>" +
      '<thead><tr><th style="text-align:left;border-bottom:1px solid #ddd;padding:4px">Plan</th>' +
      '<th style="text-align:left;border-bottom:1px solid #ddd;padding:4px">Price</th>' +
      '<th style="text-align:left;border-bottom:1px solid #ddd;padding:4px">What is included</th></tr></thead>' +
      "<tbody>" + rows + "</tbody></table>" +
      '<p style="font:12px/1.5 system-ui,sans-serif;margin:6px 0 0">Prices read from the vendor on ' +
      esc(checked) + '. Data: <a href="https://apppricedb.com/apps/' + esc(slug) +
      '/" rel="noopener">AppPriceDB</a> (CC BY 4.0).</p>';
  }

  function init() {
    var boxes = document.querySelectorAll(".apppricedb-widget");
    if (!boxes.length) return;
    var want = [];
    for (var i = 0; i < boxes.length; i++) {
      var slug = boxes[i].getAttribute("data-app");
      if (slug && want.indexOf(slug) < 0) want.push(slug);
    }
    var done = function (data) {
      var apps = (data && data.apps) || {};
      for (var j = 0; j < boxes.length; j++) {
        var s = boxes[j].getAttribute("data-app");
        var app = apps[s];
        if (!app) { boxes[j].textContent = "AppPriceDB: no data for " + s; continue; }
        render(boxes[j], s, app, app.checked || data.checked || "");
      }
    };
    if (cache) { done(cache); return; }
    fetch(DATA).then(function (r) { return r.json(); }).then(function (data) {
      cache = data; done(data);
    }).catch(function () {
      for (var k = 0; k < boxes.length; k++) {
        boxes[k].textContent = "AppPriceDB data unavailable right now.";
      }
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
