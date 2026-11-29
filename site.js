// Gridley.art — tiny, dependency-free gallery script.
// Reads artworks.json, the single data file, and renders the grid.
// Every work also has a static page, so the site works with no JavaScript.
(function () {
  var STATUS = {
    available: "Available",
    sold: "Sold",
    reserved: "Reserved",
    price_to_decide: "Price to decide"
  };
  function money(n) { return "$" + Number(n).toLocaleString("en-US"); }
  function frameClass(w) {
    var pw = w.width || w.photo_width, ph = w.height || w.photo_height;
    if (pw && ph) return pw >= ph ? "landscape" : "portrait";
    return "landscape";
  }
  function dimsText(w) {
    // Sizes are listed height by width, e.g. "36 × 24 in".
    return (w.width && w.height) ? (w.height + " × " + w.width + " in") : "Size to be added";
  }
  // If the photo file exists it is shown; if not, the placeholder block
  // is shown instead (the onerror fallback swaps it in).
  function artVisual(w) {
    var dims = dimsText(w);
    var alt = w.title + " — original " + w.medium.toLowerCase() + ((w.width && w.height) ? ", " + dims : "");
    // Width/height reserve the photo's space before it loads, so the grid
    // does not jump (layout shift). Photo pixels come from artworks.json.
    var sizeAttrs = (w.photo_width && w.photo_height) ? ' width="' + w.photo_width + '" height="' + w.photo_height + '"' : "";
    return '<img src="' + w.image + '"' + sizeAttrs + ' alt="' + alt + '" loading="lazy" class="art-photo ' + frameClass(w) + '" onerror="gridleyImgFallback(this, \'' + w.title.replace(/'/g, "\\'") + "', '" + dims + "')\">" +
      '<div class="art-frame ' + frameClass(w) + '" role="img" aria-label="Photo coming soon: ' + w.title + '" hidden>' +
      '<div class="art-frame-inner"><p class="art-frame-title">' + w.title + '</p>' +
      '<p class="art-frame-note">PHOTO COMING SOON · ' + dims.toUpperCase() + '</p></div></div>';
  }
  window.gridleyImgFallback = function (img, title, dims) {
    var ph = img.nextElementSibling;
    if (ph) { ph.hidden = false; }
    img.remove();
  };
  function statusLine(w) {
    // Sold works show only the Sold badge — never a sold price.
    if (w.status === "sold") {
      return '<p class="status-line"><span class="badge badge-sold">Sold</span></p>';
    }
    if (w.status === "price_to_decide") {
      return '<p class="status-line"><span class="badge">Price to decide</span> &nbsp;Enquire for the price.</p>';
    }
    if (w.price) {
      return '<p class="status-line"><span class="badge">' + STATUS[w.status] + "</span> &nbsp;<strong>" + money(w.price) + "</strong></p>";
    }
    return '<p class="status-line"><span class="badge">' + (STATUS[w.status] || w.status) + "</span></p>";
  }
  function card(w) {
    return '<li class="card"><a href="artwork-' + w.id + '.html">' +
      artVisual(w) +
      '<h3 class="art-title">' + w.title + "</h3>" +
      "<p>" + w.medium + " · " + dimsText(w) + "</p>" +
      statusLine(w) + "</a></li>";
  }
  // Tile slideshows on the home page: the Oil and Acrylics tiles cycle
  // through their gallery's works, one every 4 seconds, crossfading.
  // The two <img> elements in the tile take turns as the visible one.
  // No rotation when the visitor prefers reduced motion, and no slide
  // advances while the tab is hidden. Without JavaScript the first
  // image in the tile simply stays put.
  function startSlideshows(data) {
    if (window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    document.querySelectorAll("[data-slideshow]").forEach(function (el) {
      var works = data.works.filter(function (w) { return w.gallery === el.getAttribute("data-slideshow"); });
      if (works.length < 2) return;
      var imgs = el.querySelectorAll("img");
      if (imgs.length < 2) return;
      var i = 0;
      var ahead = new Image(); ahead.src = works[2 % works.length].image;
      setInterval(function () {
        if (document.hidden) return;
        var next = (i + 1) % works.length;
        var w = works[next];
        var inn = imgs[(i + 1) % 2], out = imgs[i % 2];
        inn.src = w.image;
        inn.alt = w.title + " — original " + w.medium.toLowerCase();
        inn.classList.add("is-current");
        out.classList.remove("is-current");
        var p = new Image(); p.src = works[(next + 1) % works.length].image;
        i = next;
      }, 4000);
    });
  }
  function render(data) {
    var grid = document.getElementById("gallery-grid");
    if (grid) {
      var works = data.works;
      if (grid.getAttribute("data-gallery")) {
        works = works.filter(function (w) { return w.gallery === grid.getAttribute("data-gallery"); });
      }
      if (works.length) {
        grid.innerHTML = works.map(card).join("");
      } else {
        grid.innerHTML = '<li><p>No works in this gallery yet. <a href="gallery-oil.html">See the Oil gallery</a> or <a href="contact.html">contact Joshua</a>.</p></li>';
      }
    }
    var counts = document.querySelectorAll("[data-gallery-count]");
    counts.forEach(function (el) {
      var n = data.works.filter(function (w) { return w.gallery === el.getAttribute("data-gallery-count"); }).length;
      el.textContent = n === 1 ? "1 work" : n === 0 ? "Coming soon" : n + " works";
    });
    var select = document.getElementById("work-interest");
    if (select) {
      data.works.forEach(function (w) {
        var o = document.createElement("option");
        o.value = w.title; o.textContent = w.title;
        select.appendChild(o);
      });
    }
    startSlideshows(data);
    // Artwork template page: artwork.html?id=<id>
    var detail = document.getElementById("artwork-detail");
    if (detail) {
      var id = new URLSearchParams(location.search).get("id");
      var w = data.works.find(function (x) { return x.id === id; });
      if (!w) {
        detail.innerHTML = '<p>That work was not found. <a href="index.html#gallery">See the full gallery</a>.</p>';
        return;
      }
      var i = data.works.indexOf(w);
      var prev = data.works[(i - 1 + data.works.length) % data.works.length];
      var next = data.works[(i + 1) % data.works.length];
      document.title = w.title + " — Gridley.art";
      detail.innerHTML =
        '<div class="artwork-layout"><div>' +
        artVisual(w) + '</div>' +
        '<div><p class="eyebrow">Original ' + w.medium.toLowerCase() + '</p><h1>' + w.title + '</h1>' +
        '<dl class="wall-label"><dt>Medium</dt><dd>' + w.medium + '</dd>' +
        '<dt>Size</dt><dd>' + dimsText(w) + '</dd></dl>' +
        statusLine(w) + "<p>" + w.description + "</p>" +
        '<div class="actions"><a class="btn" href="contact.html?work=' + encodeURIComponent(w.title) + '">Enquire about this work</a>' +
        '<a class="btn btn-ghost" href="' + w.shop_url + '">Shop prints &amp; merchandise</a></div></div></div>' +
        '<nav class="pager" aria-label="More works"><a href="artwork-' + prev.id + '.html"><span class="pager-label">Previous work</span>← ' + prev.title + '</a>' +
        '<a href="index.html#gallery">All works</a>' +
        '<a href="artwork-' + next.id + '.html"><span class="pager-label">Next work</span>' + next.title + ' →</a></nav>';
    }
  }
  // Progress-video facade (artwork pages): tap the thumbnail to load the
  // player in place. YouTube uses the privacy-enhanced embed; Instagram
  // reels use the Instagram embed. Without JavaScript the facade is a
  // plain link to the video.
  document.addEventListener("click", function (e) {
    var btn = e.target.closest ? e.target.closest("[data-youtube],[data-instagram]") : null;
    if (!btn) return;
    e.preventDefault();
    var frame = document.createElement("iframe");
    var yt = btn.getAttribute("data-youtube");
    if (yt) {
      frame.src = "https://www.youtube-nocookie.com/embed/" + yt + "?autoplay=1&rel=0";
      frame.title = btn.getAttribute("data-youtube-title") || "Watch the video";
      frame.allow = "accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share";
    } else {
      var ig = btn.getAttribute("data-instagram");
      frame.src = "https://www.instagram.com/reel/" + ig + "/embed/";
      frame.title = btn.getAttribute("data-instagram-title") || "Watch the video";
      frame.allow = "autoplay; clipboard-write; encrypted-media; picture-in-picture; web-share";
    }
    frame.allowFullscreen = true;
    frame.className = "video-player" + (btn.classList.contains("vertical") ? " vertical" : "");
    btn.replaceWith(frame);
  });

  fetch("artworks.json").then(function (r) { return r.json(); }).then(render).catch(function () {
    var grid = document.getElementById("gallery-grid");
    if (grid) grid.innerHTML = '<li><p>Gallery could not load. <a href="about.html">Read about Joshua</a> or <a href="contact.html">contact Joshua</a>.</p></li>';
  });
})();
