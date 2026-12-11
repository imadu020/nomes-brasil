/* Nomes do Brasil — busca instantânea + filtros (roda 100% no navegador).
   A busca ignora acentos e também encontra grafias/variantes. */
(function () {
  var DATA = window.NOMES_INDEX || [];
  function norm(s) {
    return (s || "").toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/[-_]+/g, " ").replace(/\s+/g, " ").trim();
  }
  function matchRank(e, q) {
    var n = norm(e.n);
    if (n === q) return 0;
    for (var i = 0; i < (e.v || []).length; i++) {
      if (norm(e.v[i]) === q) return 1; /* grafia exata: "luiza" → Luísa */
    }
    if (n.indexOf(q) === 0) return 2;
    if (n.indexOf(q) >= 0) return 3;
    for (var j = 0; j < (e.v || []).length; j++) {
      if (e.v[j].indexOf(q) >= 0) return 4;
    }
    return -1;
  }
  function search(q, genero, origem, letra, cap) {
    q = norm(q || "");
    var out = [];
    for (var i = 0; i < DATA.length; i++) {
      var e = DATA[i];
      if (genero && e.g !== genero) continue;
      if (origem && e.o !== origem) continue;
      if (letra && e.s.charAt(0).toUpperCase() !== letra) continue;
      var r = q ? matchRank(e, q) : 4;
      if (r < 0) continue;
      out.push({ e: e, r: r });
    }
    out.sort(function (a, b) {
      if (a.r !== b.r) return a.r - b.r;
      return a.e.n.localeCompare(b.e.n, "pt-BR");
    });
    return { total: out.length, items: out.slice(0, cap || 200) };
  }
  function cardHTML(e) {
    var g = e.g === "M" ? "Masculino" : "Feminino";
    var m = e.m.length > 130 ? e.m.slice(0, 130) + "…" : e.m;
    return '<a class="card" href="/nomes/' + e.s + '/">' +
      '<span><span class="tag">' + e.o + '</span><span class="tag plain">' + g + "</span></span>" +
      '<span class="card-title">' + e.n + "</span>" +
      '<span class="card-ex">' + m + "</span>" +
      '<span class="card-go">Ver significado →</span></a>';
  }

  // --- busca viva (qualquer página com .searchbox) ---
  var input = document.getElementById("q");
  var box = document.getElementById("search-results");
  if (input && box) {
    input.addEventListener("input", function () {
      var q = input.value.trim();
      if (q.length < 2) { box.innerHTML = ""; return; }
      var res = search(q, "", "", "", 8);
      if (!res.total) {
        box.innerHTML = '<a href="/nomes/">Nenhum nome encontrado — ver todos os nomes</a>';
        return;
      }
      box.innerHTML = res.items.map(function (it) {
        return '<a href="/nomes/' + it.e.s + '/"><strong>' + it.e.n + "</strong>" +
          '<span class="sr-m">' + it.e.o + " · " + (it.e.g === "M" ? "masc." : "fem.") + "</span></a>";
      }).join("");
    });
  }

  // --- página /nomes/: filtros completos ---
  var fg = document.getElementById("f-genero");
  var fo = document.getElementById("f-origem");
  var fl = document.getElementById("f-letra");
  var fres = document.getElementById("filter-results");
  var fcount = document.getElementById("filter-count");
  if (fres && fg) {
    var params = new URLSearchParams(location.search);
    if (params.get("q") && input) input.value = params.get("q");
    function apply() {
      var res = search(input ? input.value : "", fg.value, fo.value, fl.value, 200);
      fcount.textContent = res.total === 0
        ? "Nenhum nome com esses filtros."
        : res.total + (res.total === 1 ? " nome encontrado" : " nomes encontrados") +
          (res.total > res.items.length ? " — mostrando os primeiros " + res.items.length + "; refine a busca." : ".");
      fres.innerHTML = res.items.map(function (it) { return cardHTML(it.e); }).join("");
    }
    [fg, fo, fl].forEach(function (el) { el.addEventListener("change", apply); });
    if (input) input.addEventListener("input", apply);
    var form = document.querySelector(".searchbox");
    if (form) form.addEventListener("submit", function (ev) { ev.preventDefault(); apply(); });
    apply();
  }
})();
