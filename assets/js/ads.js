/* Nomes do Brasil — ad loader (fleet pattern).
   Slot structure is in place: page-top (leaderboard, all pages),
   page-bottom (banner + native, all pages), home-after-trending
   (homepage, after the trending list), name-mid (name pages, after
   the meaning section), list-mid (list pages, mid-list). All slots
   are labelled, in-flow, never covering content. Adsterra
   registration for this site is a console step still owed — until
   its codes are wired here, empty slots remove themselves and
   nothing shows. Keys below are EMPTY placeholders on purpose:
   do not invent codes. NO popunder, NO social bar. */
window.ADS_CONFIG = {
  slots: {
    "page-top": "",
    "page-bottom": "",
    "home-after-trending": "",
    "name-mid": "",
    "list-mid": ""
  }
};
(function () {
  var cfg = window.ADS_CONFIG || { slots: {} };
  function fill(slot) {
    var code = cfg.slots[slot.getAttribute("data-slot")];
    if (!code) return false;
    var label = document.createElement("div");
    label.className = "ad-label";
    label.textContent = "Publicidade";
    slot.appendChild(label);
    var box = document.createElement("div");
    box.innerHTML = code;
    slot.appendChild(box);
    box.querySelectorAll("script").forEach(function (old) {
      var s = document.createElement("script");
      for (var i = 0; i < old.attributes.length; i++) {
        s.setAttribute(old.attributes[i].name, old.attributes[i].value);
      }
      s.textContent = old.textContent;
      old.replaceWith(s);
    });
    slot.classList.add("filled");
    return true;
  }
  function run() {
    document.querySelectorAll(".ad-slot[data-slot]").forEach(function (slot) {
      if (!fill(slot)) {
        setTimeout(function () { slot.remove(); }, 4500);
      }
    });
  }
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", run);
  } else { run(); }
})();
