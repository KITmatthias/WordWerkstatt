// Word-Werkstatt – Vorlesen, Bild-Code, Abgabe, Hilfen, Konfetti
(function () {
  "use strict";
  var CSRF = document.querySelector('meta[name="csrf"]').content;

  // ---------------------------------------------------------------- Vorlesen
  var stimme = null;
  function stimmeWaehlen() {
    if (!("speechSynthesis" in window)) return;
    var alle = speechSynthesis.getVoices().filter(function (v) { return /^de/i.test(v.lang); });
    // Natürliche Edge-Stimmen klingen am besten
    stimme = alle.find(function (v) { return /natural/i.test(v.name); }) ||
             alle.find(function (v) { return /katja|conrad|hedda|stefan/i.test(v.name); }) || alle[0] || null;
  }
  if ("speechSynthesis" in window) {
    stimmeWaehlen();
    speechSynthesis.onvoiceschanged = stimmeWaehlen;
  }
  var aktiverKnopf = null;
  function vorlesen(text, knopf) {
    if (!("speechSynthesis" in window)) return;
    speechSynthesis.cancel();
    if (aktiverKnopf) aktiverKnopf.classList.remove("spricht");
    if (knopf && knopf === aktiverKnopf) { aktiverKnopf = null; return; }
    var u = new SpeechSynthesisUtterance(text.replace(/[„“]/g, ""));
    u.lang = "de-DE";
    u.rate = 0.9;
    if (stimme) u.voice = stimme;
    if (knopf) {
      aktiverKnopf = knopf;
      knopf.classList.add("spricht");
      u.onend = function () { knopf.classList.remove("spricht"); aktiverKnopf = null; };
    }
    speechSynthesis.speak(u);
  }
  window.vorlesen = vorlesen;
  document.addEventListener("click", function (e) {
    var k = e.target.closest("[data-vorlesen]");
    if (!k) return;
    e.preventDefault();
    var text = k.getAttribute("data-vorlesen");
    if (!text) {
      var ziel = document.querySelector(k.getAttribute("data-ziel"));
      text = ziel ? ziel.innerText : "";
    }
    vorlesen(text, k);
  });

  function senden(url, daten) {
    daten.append("csrf", CSRF);
    return fetch(url, { method: "POST", body: daten, headers: { "X-CSRF": CSRF, "Accept": "application/json" } })
      .then(function (r) {
        return r.json().catch(function () { return { fehler: "Da ist etwas schiefgegangen. Versuch es nochmal." }; });
      });
  }

  // ---------------------------------------------------------------- Bild-Code
  var codeBox = document.getElementById("code-eingabe");
  if (codeBox) {
    var gewaehlt = [];
    var punkte = codeBox.querySelectorAll(".code-punkte span");
    var meldung = document.getElementById("code-meldung");
    function zeigen() {
      punkte.forEach(function (p, i) {
        p.textContent = gewaehlt[i] ? gewaehlt[i].bild : "";
        p.classList.toggle("voll", !!gewaehlt[i]);
      });
    }
    codeBox.querySelectorAll("[data-bild]").forEach(function (b) {
      b.addEventListener("click", function () {
        if (gewaehlt.length >= 3) return;
        gewaehlt.push({ nr: b.getAttribute("data-bild"), bild: b.textContent.trim() });
        zeigen();
        if (gewaehlt.length === 3) {
          var d = new FormData();
          d.append("code", gewaehlt.map(function (g) { return g.nr; }).join("-"));
          senden(codeBox.getAttribute("data-url"), d).then(function (antwort) {
            if (antwort.weiter) { window.location = antwort.weiter; return; }
            meldung.textContent = antwort.fehler;
            meldung.style.display = "block";
            vorlesen(antwort.fehler);
            setTimeout(function () { gewaehlt = []; zeigen(); }, 600);
          });
        }
      });
    });
    var zurueck = document.getElementById("code-zurueck");
    if (zurueck) zurueck.addEventListener("click", function () { gewaehlt.pop(); zeigen(); });
  }

  // ---------------------------------------------------------------- Abgabe
  var ablage = document.getElementById("ablage");
  if (ablage) {
    var eingabe = ablage.querySelector("input[type=file]");
    var pruefe = document.getElementById("pruefe");
    var fehler = document.getElementById("abgabe-fehler");
    function hochladen(datei) {
      if (!datei) return;
      fehler.style.display = "none";
      ablage.style.display = "none";
      pruefe.classList.add("an");
      var d = new FormData();
      d.append("datei", datei);
      senden(ablage.getAttribute("data-url"), d).then(function (antwort) {
        if (antwort.weiter) { window.location = antwort.weiter; return; }
        pruefe.classList.remove("an");
        ablage.style.display = "block";
        fehler.innerHTML = "";
        var t = document.createElement("span");
        t.textContent = antwort.fehler || "Da ist etwas schiefgegangen.";
        fehler.appendChild(t);
        fehler.style.display = "block";
        vorlesen(t.textContent);
        eingabe.value = "";
      });
    }
    ablage.addEventListener("click", function (e) { if (e.target !== eingabe) eingabe.click(); });
    ablage.addEventListener("keydown", function (e) { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); eingabe.click(); } });
    eingabe.addEventListener("change", function () { hochladen(eingabe.files[0]); });
    ["dragenter", "dragover"].forEach(function (n) {
      ablage.addEventListener(n, function (e) { e.preventDefault(); ablage.classList.add("drueber"); });
    });
    ["dragleave", "drop"].forEach(function (n) {
      ablage.addEventListener(n, function (e) { e.preventDefault(); ablage.classList.remove("drueber"); });
    });
    ablage.addEventListener("drop", function (e) { hochladen(e.dataTransfer.files[0]); });
  }

  // ---------------------------------------------------------------- Hilfen
  document.querySelectorAll("[data-hilfe]").forEach(function (k) {
    k.addEventListener("click", function () {
      var stufe = k.getAttribute("data-hilfe");
      var teil = document.getElementById("hilfe-" + stufe);
      teil.classList.toggle("an");
      if (teil.classList.contains("an")) {
        teil.scrollIntoView({ behavior: "smooth", block: "start" });
        var d = new FormData();
        d.append("stufe", stufe);
        senden(k.closest("[data-hilfe-url]").getAttribute("data-hilfe-url"), d);
      }
    });
  });

  // ---------------------------------------------------------------- Konfetti
  if (document.body.hasAttribute("data-konfetti")) {
    var farben = ["#1d5ea8", "#2b7a34", "#e0a100", "#d6336c", "#7a3fb0", "#0aa2c0"];
    for (var i = 0; i < 90; i++) {
      var k = document.createElement("div");
      k.className = "konfetti";
      k.style.left = Math.random() * 100 + "vw";
      k.style.background = farben[i % farben.length];
      k.style.animationDuration = (2.5 + Math.random() * 2.5) + "s";
      k.style.animationDelay = Math.random() * 0.8 + "s";
      document.body.appendChild(k);
    }
    setTimeout(function () { document.querySelectorAll(".konfetti").forEach(function (k) { k.remove(); }); }, 6500);
  }

  // Automatisch vorlesen, wenn eine Seite das wünscht (z. B. Ergebnis)
  var auto = document.querySelector("[data-auto-vorlesen]");
  if (auto && "speechSynthesis" in window) {
    setTimeout(function () { vorlesen(auto.getAttribute("data-auto-vorlesen")); }, 400);
  }
})();
