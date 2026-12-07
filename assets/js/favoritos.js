/* Nomes do Brasil — Meus favoritos + montador de lista curta.
   Tudo roda no navegador: os favoritos ficam SOMENTE no armazenamento
   local (localStorage) deste aparelho. Nada é enviado a servidor algum.
   Significados, origens e contagens vêm verbatim de window.NOMES_INDEX
   (a mesma base das páginas); contagem "r" = registros de 2025 citados
   do ranking Arpen-Brasil — nomes fora do ranking não têm contagem. */
(function () {
  var KEY = "nomes-brasil-favoritos";
  var DATA = window.NOMES_INDEX || [];
  var BY_SLUG = {};
  DATA.forEach(function (e) { BY_SLUG[e.s] = e; });

  function getFavs() {
    try {
      var raw = localStorage.getItem(KEY);
      var arr = raw ? JSON.parse(raw) : [];
      return Array.isArray(arr) ? arr.filter(function (s) { return BY_SLUG[s]; }) : [];
    } catch (err) { return []; }
  }
  function setFavs(list) {
    try { localStorage.setItem(KEY, JSON.stringify(list)); } catch (err) {}
  }
  function isFav(slug) { return getFavs().indexOf(slug) >= 0; }
  function toggleFav(slug) {
    var list = getFavs();
    var i = list.indexOf(slug);
    if (i >= 0) { list.splice(i, 1); } else { list.push(slug); }
    setFavs(list);
    try { document.dispatchEvent(new Event("nb-favs-changed")); } catch (err) {}
    return list;
  }
  // exposto para testes e reuso
  window.NB_FAV = { get: getFavs, set: setFavs, toggle: toggleFav, isFav: isFav, KEY: KEY };

  function esc(s) {
    return String(s == null ? "" : s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  }
  function genero(e) { return e.g === "M" ? "Masculino" : "Feminino"; }
  function fmt(n) { return n.toLocaleString("pt-BR"); }

  function syncButtons() {
    document.querySelectorAll("[data-fav]").forEach(function (btn) {
      var on = isFav(btn.getAttribute("data-fav"));
      btn.classList.toggle("saved", on);
      btn.textContent = on ? "Salvo em Meus favoritos ✓ — tocar para remover"
                           : "Salvar em Meus favoritos";
    });
  }
  document.querySelectorAll("[data-fav]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      toggleFav(btn.getAttribute("data-fav"));
      syncButtons();
      renderFavs();
    });
  });
  syncButtons();

  // ---------------------------------------------------------- favoritos
  var favCards = document.getElementById("fav-cards");
  var favEmpty = document.getElementById("fav-empty");
  var favCompare = document.getElementById("fav-compare");
  function renderFavs() {
    if (!favCards || !favCompare) return;
    var favs = getFavs().map(function (s) { return BY_SLUG[s]; }).filter(Boolean);
    if (favEmpty) favEmpty.style.display = favs.length ? "none" : "";
    favCards.innerHTML = favs.map(function (e) {
      var m = e.m.length > 130 ? e.m.slice(0, 130) + "…" : e.m;
      return '<div class="card"><span><span class="tag">' + esc(e.o) + '</span>' +
        '<span class="tag plain">' + genero(e) + "</span></span>" +
        '<span class="card-title"><a href="/nomes/' + e.s + '/">' + esc(e.n) + "</a></span>" +
        '<span class="card-ex">' + esc(m) + "</span>" +
        '<span class="card-go"><button class="fav-btn saved" type="button" data-fav="' + e.s + '">Remover</button></span></div>';
    }).join("");
    favCards.querySelectorAll("[data-fav]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        toggleFav(btn.getAttribute("data-fav"));
        syncButtons();
        renderFavs();
      });
    });
    if (!favs.length) {
      favCompare.innerHTML = '<p class="small">Salve pelo menos um nome para ver a comparação de significado, origem, gênero e registros de 2025.</p>';
      return;
    }
    var rows = favs.map(function (e) {
      var pop = (typeof e.r === "number")
        ? fmt(e.r) + " registros em 2025"
        : "Sem contagem no ranking de 2025";
      return "<tr><td><strong>" + esc(e.n) + "</strong></td><td>" + esc(e.m) + "</td><td>" +
        esc(e.o) + "</td><td>" + genero(e) + "</td><td>" + pop + "</td></tr>";
    }).join("");
    favCompare.innerHTML = '<table class="data"><thead><tr><th>Nome</th><th>Significado</th>' +
      "<th>Origem</th><th>Gênero</th><th>Popularidade (Arpen-Brasil)</th></tr></thead><tbody>" +
      rows + "</tbody></table>" +
      '<p class="small">Popularidade = registros de nascimento em 2025, levantamento Arpen-Brasil (Portal da Transparência do Registro Civil), exatamente como citado nas páginas dos nomes. Nomes fora do ranking aparecem sem contagem — não estimamos números.</p>';
  }
  renderFavs();
  // salvar a partir da seção "Combina com…" (recursos.js) atualiza tudo aqui
  document.addEventListener("nb-favs-changed", function () { syncButtons(); renderFavs(); });

  var favPrint = document.getElementById("fav-print");
  if (favPrint) favPrint.addEventListener("click", function () {
    document.body.setAttribute("data-print", "favoritos");
    window.print();
  });

  // ------------------------------------------------- montador de lista
  var bG = document.getElementById("b-genero");
  var bL = document.getElementById("b-letra");
  var bO = document.getElementById("b-origem");
  var bRes = document.getElementById("b-results");
  var bCount = document.getElementById("b-count");
  if (bG && bL && bO && bRes) {
    var letras = {}, origens = {};
    DATA.forEach(function (e) {
      letras[e.s.charAt(0).toUpperCase()] = true;
      origens[e.o] = true;
    });
    Object.keys(letras).sort().forEach(function (l) {
      var o = document.createElement("option"); o.value = l; o.textContent = l; bL.appendChild(o);
    });
    Object.keys(origens).sort(function (a, b) { return a.localeCompare(b, "pt-BR"); }).forEach(function (oName) {
      var o = document.createElement("option"); o.value = oName; o.textContent = oName; bO.appendChild(o);
    });
    var CAP = 24;
    document.getElementById("b-gerar").addEventListener("click", function () {
      var out = DATA.filter(function (e) {
        if (bG.value && e.g !== bG.value) return false;
        if (bL.value && e.s.charAt(0).toUpperCase() !== bL.value) return false;
        if (bO.value && e.o !== bO.value) return false;
        return true;
      }).sort(function (a, b) { return a.n.localeCompare(b.n, "pt-BR"); });
      bCount.textContent = out.length === 0
        ? "Nenhum nome combina com esses filtros — tente afrouxar um deles."
        : out.length + (out.length === 1 ? " nome combina" : " nomes combinam") +
          (out.length > CAP ? " — mostrando os primeiros " + CAP + " em ordem alfabética." : ".");
      bRes.innerHTML = out.slice(0, CAP).map(function (e) {
        var pop = (typeof e.r === "number") ? ' <span class="small">(' + fmt(e.r) + " registros em 2025)</span>" : "";
        return '<div class="short-row"><div><a href="/nomes/' + e.s + '/"><strong>' + esc(e.n) + "</strong></a>" + pop +
          '<br><span class="small">' + esc(e.o) + " · " + genero(e) + " — " + esc(e.m) + "</span></div>" +
          '<button class="fav-btn" type="button" data-fav="' + e.s + '">Salvar</button></div>';
      }).join("");
      bRes.querySelectorAll("[data-fav]").forEach(function (btn) {
        btn.addEventListener("click", function () {
          toggleFav(btn.getAttribute("data-fav"));
          syncButtons();
          renderFavs();
          // re-sincroniza os botões da lista recém-renderizada
          bRes.querySelectorAll("[data-fav]").forEach(function (b2) {
            var on = isFav(b2.getAttribute("data-fav"));
            b2.classList.toggle("saved", on);
            b2.textContent = on ? "Salvo ✓" : "Salvar";
          });
        });
      });
      bRes.querySelectorAll("[data-fav]").forEach(function (b2) {
        var on = isFav(b2.getAttribute("data-fav"));
        b2.classList.toggle("saved", on);
        b2.textContent = on ? "Salvo ✓" : "Salvar";
      });
    });
    var bPrint = document.getElementById("b-print");
    if (bPrint) bPrint.addEventListener("click", function () {
      document.body.setAttribute("data-print", "lista");
      window.print();
    });
  }
})();
