// Shorts: render from videos.json (refreshed daily by scripts/update_videos.py),
// with a hard-coded fallback. Click-to-load: no YouTube request until play is pressed.
(function () {
  var MAX = 8;
  var FALLBACK = [
    {id: "1nL8qBBYz5o", title: "The most impressive candidate is often the riskiest hire"},
    {id: "nvuOUR2dVsc", title: "It's 2 a.m. and you're replaying that meeting"},
    {id: "ekINMQW9bBo", title: "Bad day or bad pattern? The 3P test"},
    {id: "28CbKL2Wze0", title: "For years I repeated patterns at work I never questioned"},
    {id: "x6a2Gt5MdP4", title: "Someone is rewriting your reputation in meetings you're not in"},
    {id: "WK46BZ5yXKE", title: "In global teams, \"yes\" can mean \"no\""},
    {id: "HFOwQGXHL4E", title: "Your brain has a bouncer (and he's ruining your meetings)"},
    {id: "PtCjaA4wqUM", title: "Your micromanager isn't controlling. They're scared."}
  ];
  var list = document.getElementById("shorts");
  var llist = document.getElementById("longs-list");
  if (!list) return;

  var pop = null, popBody = null, lastBtn = null;
  function closePop() {
    if (!pop) return;
    popBody.textContent = "";
    if (pop.open && pop.close) pop.close(); else pop.removeAttribute("open");
    document.body.style.overflow = "";
    if (lastBtn) lastBtn.focus();
  }
  function openPop(id, title, btn, wide) {
    if (!pop) {
      pop = document.createElement("dialog");
      pop.className = "vpop";
      pop.setAttribute("aria-label", "Video");
      var inner = document.createElement("div");
      inner.className = "vpop-in";
      var x = document.createElement("button");
      x.type = "button"; x.className = "vpop-x";
      x.setAttribute("aria-label", "Close video"); x.textContent = "\u00d7";
      x.addEventListener("click", closePop);
      popBody = document.createElement("div");
      inner.appendChild(x); inner.appendChild(popBody);
      pop.appendChild(inner);
      pop.addEventListener("click", function (e) { if (e.target === pop) closePop(); });
      pop.addEventListener("cancel", function (e) { e.preventDefault(); closePop(); });
      document.body.appendChild(pop);
    }
    lastBtn = btn;
    pop.classList.toggle("wide", !!wide);
    var f = document.createElement("iframe");
    f.className = "short-frame";
    f.src = "https://www.youtube-nocookie.com/embed/" + id + "?autoplay=1&playsinline=1&rel=0";
    f.title = title;
    f.allow = "autoplay; encrypted-media; picture-in-picture; fullscreen";
    f.allowFullscreen = true;
    var cap = document.createElement("span");
    cap.className = "short-title";
    cap.textContent = title;
    popBody.textContent = "";
    popBody.appendChild(f); popBody.appendChild(cap);
    if (pop.showModal) pop.showModal(); else pop.setAttribute("open", "");
    document.body.style.overflow = "hidden";
    pop.querySelector(".vpop-x").focus();
  }

  function valid(v) { return v && typeof v.id === "string" && /^[\w-]{6,20}$/.test(v.id); }

  var LONG_COVERS = ["u-H-JdaK4rw", "0hMuMNXAt14", "rV7aQD1UTNQ"];
  function render(videos, target, wide) {
    videos = (videos || []).filter(valid).slice(0, MAX);
    if (!videos.length && !wide) videos = FALLBACK;
    target = target || list;
    target.textContent = "";
    videos.forEach(function (v) {
      var title = (v.title || "Video by Cris Calin").trim();
      var li = document.createElement("li");
      var btn = document.createElement("button");
      btn.type = "button";
      btn.className = "short-play";
      btn.setAttribute("aria-label", "Play video: " + title);
      var thumb = document.createElement("span");
      thumb.className = "short-thumb";
      var img = document.createElement("img");
      var own = wide && LONG_COVERS.indexOf(v.id) > -1;
      if (own) {
        img.src = "/img/longs/" + v.id + "-1280.webp";
        img.srcset = "/img/longs/" + v.id + "-1280.webp 1280w, /img/longs/" + v.id + "-full.webp 1920w";
        img.sizes = "(max-width: 900px) 100vw, 33vw";
        img.onerror = function () { img.onerror = null; img.removeAttribute("srcset"); img.src = "https://i.ytimg.com/vi/" + v.id + "/maxresdefault.jpg"; };
      } else {
        var yt = "https://i.ytimg.com/vi/" + v.id + "/";
        if (wide) {
          img.src = yt + "maxresdefault.jpg";
          img.onerror = function () { img.onerror = null; img.src = yt + "hqdefault.jpg"; };
        } else {
          /* her own cover file first (1080x1920), then YouTube's vertical frame, then the small one */
          img.src = "/img/shorts/hi/" + v.id + ".webp";
          img.onerror = function () {
            img.onerror = function () { img.onerror = null; img.src = yt + "hqdefault.jpg"; };
            img.src = yt + "oar2.jpg";
          };
        }
      }
      img.alt = "";
      img.loading = "lazy";
      img.width = wide ? 1280 : 1080; img.height = wide ? 720 : 1920;
      thumb.appendChild(img);
      var t = document.createElement("span");
      t.className = "short-title";
      t.textContent = title;
      btn.appendChild(thumb);
      btn.appendChild(t);
      btn.addEventListener("click", function () { openPop(v.id, title, btn, wide); });
      li.appendChild(btn);
      target.appendChild(li);
    });
  }

  fetch("videos.json", {cache: "no-cache"})
    .then(function (r) { if (!r.ok) throw 0; return r.json(); })
    .then(function (d) { render(d && d.shorts); if (llist) { render(d && d.long, llist, true); if (!llist.children.length) { var h = document.getElementById("longs"); if (h) h.hidden = true; } } })
    .catch(function () { render(FALLBACK); });
})();

/* latest short tag: updated daily from videos.json (GitHub Action) */
(function(){var el=document.getElementById('latest-tag');if(!el||!window.fetch)return;
fetch('videos.json',{cache:'no-cache'}).then(function(r){return r.json()}).then(function(d){var v=(d.shorts||[])[0];if(!v||!v.published)return;
var days=Math.floor((Date.now()-new Date(v.published).getTime())/864e5);
el.textContent= days<=0?'\u25B6 New short today':(days===1?'\u25B6 New short from yesterday':(days<8?'\u25B6 New short, '+days+' days ago':'\u25B6 Latest short'));}).catch(function(){});
el.addEventListener('click',function(){var b=document.querySelector('#shorts .short-play');if(b)b.click();else location.hash='#videos';});})();

/* Menu anchors: load lazy images first so the layout stops shifting, then land exactly on the section. */
(function(){
  document.querySelectorAll('.top a[href^="#"]').forEach(function(a){
    a.addEventListener('click',function(e){
      var t=document.querySelector(a.getAttribute('href'));
      if(!t)return;
      e.preventDefault();
      document.querySelectorAll('img[loading="lazy"]').forEach(function(i){i.loading='eager';});
      var go=function(smooth){
        var y=t.getBoundingClientRect().top+window.scrollY-76;
        window.scrollTo({top:y,behavior:smooth?'smooth':'auto'});
      };
      go(true);
      [500,1000,1800].forEach(function(ms){setTimeout(function(){
        var d=t.getBoundingClientRect().top-76;
        if(Math.abs(d)>6)go(false);
      },ms);});
      history.replaceState(null,'',a.getAttribute('href'));
    });
  });
})();
