/* Site Ambien — menus, thèmes, polices, lightbox, pellicules, curseur. Sans dépendance. */
(function () {
  "use strict";
  var D = document, H = D.documentElement;
  var R = H.getAttribute("data-racine") || "./";
  var LECTEUR = H.hasAttribute("data-lecteur");

  function lire(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function ecrire(k, v) { try { localStorage.setItem(k, v); } catch (e) { /* bloqué en file:// */ } }

  var THEMES = [
    ["clair", "Clair (ivoire cire)"], ["sombre", "Sombre (cire brûlée)"], ["lavande", "Lavande de Provence"],
    ["nuit", "Nuit d’encre"], ["menthe", "Menthe glacée"], ["foret", "Forêt profonde"],
    ["coucher", "Coucher de soleil"], ["braise", "Braise"], ["lagon", "Lagon"], ["abysses", "Abysses"],
    ["journal", "Papier journal"], ["ardoise", "Ardoise"], ["barbe", "Barbe à papa"], ["neon", "Néon rétro"],
    ["sable", "Sable du désert"], ["chocolat", "Chocolat chaud"], ["citron", "Citron pressé"],
    ["terminal", "Terminal vert"], ["givre", "Givre nordique"], ["aurore", "Aurore boréale"],
    ["cerise", "Cerise"], ["vin", "Vin de Bourgogne"], ["minuit", "Minuit doré"]
  ];
  // Table des 9 polices posée par le script anti-flash du <head>
  var POLICES = window.POLICES || [["Calligraphie", "'Segoe Script','Brush Script MT',cursive"]];

  /* ---------- Thème ---------- */
  function themeActif() { return H.getAttribute("data-theme") || "clair"; }
  function appliquerTheme(id) {
    if (!THEMES.some(function (t) { return t[0] === id; })) return;
    H.setAttribute("data-theme", id);
    var bs = D.querySelectorAll("#panneau-themes .btn-theme");
    for (var i = 0; i < bs.length; i++) bs[i].setAttribute("aria-pressed", bs[i].getAttribute("data-theme-id") === id ? "true" : "false");
  }

  /* ---------- Police ---------- */
  function indicePolice() {
    var n = lire("police"), i;
    for (i = 0; i < POLICES.length; i++) if (POLICES[i][0] === n) return i;
    return 0;
  }
  function appliquerPolice(i) {
    var p = POLICES[i] || POLICES[0];
    H.style.setProperty("--police", p[1]);
    var b = D.getElementById("btn-police");
    if (b) b.textContent = "Aa " + p[0];
  }

  /* ---------- Réparation des menus (menu.js injecte nav.menu DANS notre header) ---------- */
  function reparerMenus() {
    var b = D.body, soc = D.querySelector("nav.social-menu"), tb = D.querySelector("header.toolbar");
    var menus = D.querySelectorAll("nav.menu"), menu = menus[0] || null, i;
    for (i = 1; i < menus.length; i++) menus[i].parentNode.removeChild(menus[i]);
    if (LECTEUR) { if (menu) menu.parentNode.removeChild(menu); return; }
    if (soc && b.firstElementChild !== soc) b.insertBefore(soc, b.firstChild);
    var apres = soc;
    if (menu) {
      if (apres) apres.insertAdjacentElement("afterend", menu); else b.insertBefore(menu, b.firstChild);
      apres = menu;
    }
    if (tb) {
      if (apres) { if (apres.nextElementSibling !== tb) apres.insertAdjacentElement("afterend", tb); }
      else if (b.firstElementChild !== tb) b.insertBefore(tb, b.firstChild);
    }
    [soc, menu, tb].forEach(function (e) { if (e) e.removeAttribute("style"); });
    appliquerPolice(indicePolice());
  }

  /* ---------- Panneau des thèmes ---------- */
  function panneau() { return D.getElementById("panneau-themes"); }
  function construirePanneau(p) {
    if (p.querySelector(".grille-themes")) return;
    var h = '<p class="panneau-titre">Choisissez votre ambiance (' + THEMES.length + ' thèmes)</p><div class="grille-themes">';
    THEMES.forEach(function (t) {
      h += '<button type="button" class="btn-theme apercu-' + t[0] + '" data-theme-id="' + t[0] + '" aria-pressed="false">' +
        '<span class="pastilles" aria-hidden="true"><i></i><i></i><i></i></span><span>' + t[1] + '</span></button>';
    });
    p.innerHTML = h + "</div>";
    appliquerTheme(themeActif());
  }
  function ouvrirPanneau() {
    var p = panneau(), b = D.getElementById("btn-themes");
    if (!p || !b) return;
    construirePanneau(p);
    p.hidden = false; b.setAttribute("aria-expanded", "true");
    var actif = p.querySelector('.btn-theme[aria-pressed="true"]') || p.querySelector(".btn-theme");
    if (actif) actif.focus();
  }
  function fermerPanneau(rendreFocus) {
    var p = panneau(), b = D.getElementById("btn-themes");
    if (!p || p.hidden) return;
    p.hidden = true; if (b) { b.setAttribute("aria-expanded", "false"); if (rendreFocus) b.focus(); }
  }

  /* ---------- Fenêtres lecteurs (une seule fonction pour les deux boutons) ---------- */
  function message(txt) {
    var m = D.getElementById("message-popup");
    if (!m) { m = D.createElement("div"); m.id = "message-popup"; m.setAttribute("role", "alert"); D.body.appendChild(m); }
    m.textContent = txt; m.hidden = false;
    clearTimeout(message.t); message.t = setTimeout(function () { m.hidden = true; }, 7000);
  }
  function fenetre(idBouton, page, nom, dimensions) {
    var w = null;
    try { w = window.open("", nom, dimensions); } catch (e) { w = null; }
    if (!w) { message("Autorisez les fenêtres pop-up pour ce site afin d’ouvrir " + (D.getElementById("btn-videos") ? "les lecteurs (musique, vidéos)." : "le lecteur de musique.")); return; }
    var aCharger;
    // Fenêtre neuve = about:blank (même origine). Lecteur déjà ouvert en file:// = autre origine → exception → ne pas recharger.
    try { var h = w.location.href; aCharger = h === "about:blank" || h.indexOf(page) < 0; } catch (e) { aCharger = false; }
    if (aCharger) w.location.href = new URL(R + "_site/" + page, location.href).href;
    try { w.focus(); } catch (e) { /* rien */ }
    var b = D.getElementById(idBouton); if (b) b.setAttribute("data-ouvert", "1");
  }

  /* ---------- Clics (délégation : survit au innerHTML de menu.js) ---------- */
  function surClic(e) {
    var p = panneau(), cible = e.target.closest ? e.target.closest("button, a") : null;
    if (p && !p.hidden && !(e.target.closest && e.target.closest("#panneau-themes, #btn-themes"))) fermerPanneau(false);
    if (!cible) return;
    switch (cible.id) {
      case "btn-musique": fenetre("btn-musique", "musique.html", "lecteurPascal", "width=420,height=640"); return;
      case "btn-videos": fenetre("btn-videos", "videos.html", "lecteurVideos", "width=480,height=900"); return;
      case "btn-police": {
        var i = (indicePolice() + 1) % POLICES.length;
        ecrire("police", POLICES[i][0]); appliquerPolice(i); return;
      }
      case "btn-themes": if (p && !p.hidden) fermerPanneau(false); else ouvrirPanneau(); return;
    }
    if (cible.classList.contains("btn-theme")) {
      var id = cible.getAttribute("data-theme-id");
      ecrire("theme", id); appliquerTheme(id); fermerPanneau(true);
    }
  }

  /* ---------- Infos médias (taille, dimensions, durée lues par le navigateur) ---------- */
  function mmss(s) { if (!isFinite(s)) return "?"; s = Math.round(s); return Math.floor(s / 60) + ":" + ("0" + (s % 60)).slice(-2); }
  function infosMedias() {
    D.querySelectorAll(".media img").forEach(function (img) {
      var art = img.closest(".media"), d = art && art.querySelector(".dims");
      if (!d || d.hasAttribute("data-fixe")) return;
      function f() { if (img.naturalWidth) d.textContent = img.naturalWidth + " × " + img.naturalHeight + " px"; }
      if (img.complete) f(); img.addEventListener("load", f);
    });
    D.querySelectorAll(".media video, .media audio").forEach(function (m) {
      var art = m.closest(".media");
      function f() {
        var du = art.querySelector(".duree"); if (du) du.textContent = mmss(m.duration);
        var d = art.querySelector(".dims"); if (d && m.videoWidth) d.textContent = m.videoWidth + " × " + m.videoHeight + " px";
      }
      if (m.readyState >= 1) f(); m.addEventListener("loadedmetadata", f);
    });
  }
  function exclusiviteMedias() {
    D.addEventListener("play", function (e) {
      D.querySelectorAll("video, audio").forEach(function (m) { if (m !== e.target) m.pause(); });
      var a = e.target.closest && e.target.closest(".media"); if (a) a.classList.add("tourne");
    }, true);
    ["pause", "ended"].forEach(function (ev) {
      D.addEventListener(ev, function (e) { var a = e.target.closest && e.target.closest(".media"); if (a) a.classList.remove("tourne"); }, true);
    });
  }

  /* ---------- Lightbox ---------- */
  var lb = null, lbItems = [], lbIndex = 0, lbOrigine = null;
  function lightbox() {
    lbItems = Array.prototype.slice.call(D.querySelectorAll("[data-lb]"));
    if (!lbItems.length) return;
    lb = D.createElement("div");
    lb.id = "lightbox"; lb.hidden = true;
    lb.setAttribute("role", "dialog"); lb.setAttribute("aria-modal", "true"); lb.setAttribute("aria-label", "Visionneuse");
    lb.innerHTML = '<button type="button" class="lb-fermer" aria-label="Fermer">×</button>' +
      '<button type="button" class="lb-prec" aria-label="Précédent">←</button>' +
      '<figure><div class="lb-media"></div><figcaption><span class="lb-compteur"></span> · <span class="lb-nom"></span> · <span class="lb-dims"></span></figcaption></figure>' +
      '<button type="button" class="lb-suiv" aria-label="Suivant">→</button>';
    D.body.appendChild(lb);
    lb.querySelector(".lb-fermer").addEventListener("click", fermerLb);
    lb.querySelector(".lb-prec").addEventListener("click", function () { montrerLb(lbIndex - 1); });
    lb.querySelector(".lb-suiv").addEventListener("click", function () { montrerLb(lbIndex + 1); });
    lb.addEventListener("click", function (e) { if (e.target === lb || e.target.tagName === "FIGURE") fermerLb(); });
    lbItems.forEach(function (el, i) {
      el.addEventListener("click", function (e) { e.preventDefault(); lbOrigine = el; ouvrirLb(i); });
    });
  }
  function ouvrirLb(i) {
    D.querySelectorAll("video, audio").forEach(function (m) { m.pause(); });
    lb.hidden = false; montrerLb(i); lb.querySelector(".lb-fermer").focus();
  }
  function montrerLb(i) {
    var n = lbItems.length; lbIndex = (i + n) % n;
    var el = lbItems[lbIndex], src = el.getAttribute("data-lb"), nom = el.getAttribute("data-nom") || "";
    var zone = lb.querySelector(".lb-media"), dims = lb.querySelector(".lb-dims");
    var ancien = zone.querySelector("video"); if (ancien) ancien.pause();
    zone.innerHTML = ""; dims.textContent = "…";
    lb.querySelector(".lb-compteur").textContent = (lbIndex + 1) + " / " + n;
    lb.querySelector(".lb-nom").textContent = nom;
    var m;
    if (el.getAttribute("data-type") === "video") {
      m = D.createElement("video"); m.controls = true; m.preload = "metadata"; m.src = src;
      if (el.getAttribute("data-poster")) m.poster = el.getAttribute("data-poster");
      m.addEventListener("loadedmetadata", function () { dims.textContent = m.videoWidth + " × " + m.videoHeight + " px · " + mmss(m.duration); });
    } else {
      m = D.createElement("img"); m.alt = nom;
      m.addEventListener("load", function () { dims.textContent = m.naturalWidth + " × " + m.naturalHeight + " px"; });
      m.src = src;
    }
    zone.appendChild(m);
  }
  function fermerLb() {
    if (!lb || lb.hidden) return;
    var v = lb.querySelector("video"); if (v) v.pause();
    lb.hidden = true; lb.querySelector(".lb-media").innerHTML = "";
    if (lbOrigine) lbOrigine.focus();
  }

  /* ---------- Clavier global ---------- */
  function surTouche(e) {
    if (lb && !lb.hidden) {
      if (e.key === "Escape") { e.preventDefault(); fermerLb(); }
      else if (e.key === "ArrowRight") { e.preventDefault(); montrerLb(lbIndex + 1); }
      else if (e.key === "ArrowLeft") { e.preventDefault(); montrerLb(lbIndex - 1); }
      return;
    }
    var p = panneau();
    if (e.key === "Escape" && p && !p.hidden) { e.preventDefault(); fermerPanneau(true); }
  }

  /* ---------- Pellicule « Copeaux » : inclinaison, molette, flèches ---------- */
  function inclinaisons() {
    D.querySelectorAll(".carte-pellicule, .case").forEach(function (c) {
      c.style.setProperty("--r", (Math.random() * 4 - 2).toFixed(2) + "deg");
    });
  }
  function pellicules() {
    D.querySelectorAll(".pellicule").forEach(function (p) {
      p.addEventListener("wheel", function (e) {
        if (Math.abs(e.deltaY) > Math.abs(e.deltaX) && p.scrollWidth > p.clientWidth) { p.scrollLeft += e.deltaY; e.preventDefault(); }
      }, { passive: false });
      p.addEventListener("keydown", function (e) {
        if (e.target !== p) return;
        var pas = 290;
        if (e.key === "ArrowRight") { p.scrollBy({ left: pas }); e.preventDefault(); }
        if (e.key === "ArrowLeft") { p.scrollBy({ left: -pas }); e.preventDefault(); }
      });
    });
  }

  /* ---------- Pellicule défilante automatique (bas de chaque page) ---------- */
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function piedPellicule() {
    var data = window.DONNEES_PELLICULE;
    if (LECTEUR || !data || !data.length) return;
    function liste(copie) {
      var h = '<ul' + (copie ? ' aria-hidden="true"' : "") + ">";
      data.forEach(function (d) {
        h += '<li><a href="' + esc(R + d.l) + '"' + (copie ? ' tabindex="-1"' : "") + '><img src="' + esc(R + d.i) +
          '" alt="' + (copie ? "" : esc(d.n)) + '" loading="lazy" width="180" height="101"><span>' + esc(d.n) + "</span></a></li>";
      });
      return h + "</ul>";
    }
    var f = D.createElement("footer");
    f.className = "pied-pellicule";
    f.setAttribute("aria-label", "Défilé des images");
    f.innerHTML = "<h2>Défilé des images</h2><p class=\"note\">Survolez pour mettre en pause · cliquez une miniature pour ouvrir l’image</p>" +
      '<div class="pied-fenetre"><div class="pied-piste">' + liste(false) + liste(true) + "</div></div>";
    D.body.appendChild(f);
  }

  /* ---------- Curseur animé ---------- */
  function curseur() {
    if (!window.matchMedia || !matchMedia("(pointer: fine)").matches) return;
    var reduit = matchMedia("(prefers-reduced-motion: reduce)").matches;
    var SEL = "a, button, input, video, audio, [data-lb], label, select";
    H.classList.add("curseur-actif");
    var a = D.createElement("div"); a.id = "curseur-anneau"; a.setAttribute("aria-hidden", "true"); D.body.appendChild(a);
    var cv = null, ctx = null, parts = [];
    function taille() { var r = window.devicePixelRatio || 1; cv.width = innerWidth * r; cv.height = innerHeight * r; ctx.setTransform(r, 0, 0, r, 0, 0); }
    if (!reduit) {
      cv = D.createElement("canvas"); cv.id = "curseur-trainee"; cv.setAttribute("aria-hidden", "true");
      D.body.appendChild(cv); ctx = cv.getContext("2d"); taille(); addEventListener("resize", taille);
    }
    var mx = 0, my = 0, x = 0, y = 0, bouge = false, boucle = false;
    function lancer() { if (!boucle) { boucle = true; requestAnimationFrame(pas); } }
    function pas() {
      var f = reduit ? 1 : 0.35;
      x += (mx - x) * f; y += (my - y) * f;
      a.style.transform = "translate3d(" + x.toFixed(1) + "px," + y.toFixed(1) + "px,0)";
      if (ctx) {
        ctx.clearRect(0, 0, innerWidth, innerHeight);
        for (var i = parts.length - 1; i >= 0; i--) {
          var p = parts[i];
          p.x += p.vx; p.y += p.vy; p.vy += 0.03; p.r *= 0.95; p.a -= 0.03;
          if (p.a <= 0 || p.r < 0.3) { parts.splice(i, 1); continue; }
          ctx.beginPath(); ctx.arc(p.x, p.y, p.r, 0, 6.2832);
          ctx.fillStyle = "rgba(" + p.c + "," + p.a.toFixed(2) + ")";
          ctx.shadowBlur = 8; ctx.shadowColor = "rgba(" + p.c + ",0.9)"; ctx.fill();
        }
      }
      if (Math.abs(mx - x) > 0.3 || Math.abs(my - y) > 0.3 || parts.length) requestAnimationFrame(pas);
      else { boucle = false; if (ctx) ctx.clearRect(0, 0, innerWidth, innerHeight); }
    }
    D.addEventListener("mousemove", function (e) {
      mx = e.clientX; my = e.clientY;
      if (!bouge || reduit) { x = mx; y = my; }
      bouge = true; a.classList.add("visible");
      if (ctx) for (var k = 0; k < 2; k++) {
        if (parts.length >= 160) parts.shift();
        parts.push({ x: mx, y: my, vx: (Math.random() - 0.5) * 1.2, vy: Math.random() * 0.6 + 0.2,
          r: 1.6 + Math.random() * 3.2, a: 1, c: Math.random() < 0.5 ? "255,42,85" : "255,150,60" });
      }
      lancer();
    }, { passive: true });
    D.addEventListener("mouseout", function (e) { if (!e.relatedTarget) a.classList.remove("visible"); });
    D.addEventListener("mouseover", function (e) { a.classList.toggle("survol", !!(e.target.closest && e.target.closest(SEL))); });
    D.addEventListener("mousedown", function () { a.classList.remove("clic"); void a.offsetWidth; a.classList.add("clic"); });
  }

  /* ---------- Synchronisation entre pages et fenêtres ---------- */
  window.addEventListener("storage", function (e) {
    if (e.key === "theme" && e.newValue) appliquerTheme(e.newValue);
    if (e.key === "police") appliquerPolice(indicePolice());
  });

  function init() {
    reparerMenus();
    appliquerTheme(themeActif());
    D.addEventListener("click", surClic);
    D.addEventListener("keydown", surTouche);
    infosMedias(); exclusiviteMedias(); lightbox();
    inclinaisons(); pellicules(); piedPellicule(); curseur();
  }
  if (D.readyState === "loading") D.addEventListener("DOMContentLoaded", init); else init();
  window.addEventListener("load", reparerMenus);
  setTimeout(reparerMenus, 800);
})();
