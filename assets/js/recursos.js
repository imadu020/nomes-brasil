/* Nomes do Brasil — Wave D: combinador de nomes ("Combina com…") e
   Nome do Dia. Funções puras testáveis (Node) + ligação no navegador.

   REGRAS DE DADOS (iguais às do build.py):
   - "Variantes" = somente o que o campo de variantes da base diz:
     A é variante de B quando a lista de variantes de um cita o outro.
     Nada de variantes inventadas ou inferidas por som/grafia.
   - "Mesmo estilo" = mesma origem E mesmo gênero na base — rotulado
     como estilo, nunca como variante.
   - Popularidade = somente a contagem "r" do índice (registros de 2025
     do ranking Arpen-Brasil). Sem "r", a linha honesta é exibida.
   - Nome do Dia: determinístico pela data (fuso America/Sao_Paulo no
     navegador) — o mesmo nome para todos os visitantes naquele dia,
     sem servidor e sem sorteio a cada visita. */
(function () {
  "use strict";

  function normKey(s) {
    // mesma normalização do build.py: minúsculas, sem acentos
    return String(s == null ? "" : s).toLowerCase().normalize("NFD")
      .replace(/[̀-ͯ]/g, "");
  }

  function indexBySlug(data) {
    var by = {};
    (data || []).forEach(function (e) { by[e.s] = e; });
    return by;
  }

  // Arestas de variantes nos DOIS sentidos, só a partir do campo "v".
  function variantEdges(data) {
    var by = indexBySlug(data);
    var edges = {};
    (data || []).forEach(function (e) {
      edges[e.s] = edges[e.s] || {};
      (e.v || []).forEach(function (v) {
        // "v" guarda as variantes já normalizadas; casa com o nome normalizado
        Object.keys(by).forEach(function (s) {
          if (s !== e.s && normKey(by[s].n) === v) {
            edges[e.s][s] = true;
            edges[s] = edges[s] || {};
            edges[s][e.s] = true;
          }
        });
      });
    });
    return edges;
  }

  /* combinaCom(data, slug) -> { variantes: [entradas], estilo: [entradas] }
     variantes: ligadas pelo campo de variantes da base (dado, não palpite).
     estilo: mesma origem e mesmo gênero, excluindo as variantes. */
  function combinaCom(data, slug, edges) {
    var by = indexBySlug(data);
    var e = by[slug];
    if (!e) return { variantes: [], estilo: [] };
    edges = edges || variantEdges(data);
    var varSlugs = edges[slug] || {};
    var variantes = Object.keys(varSlugs).map(function (s) { return by[s]; })
      .filter(Boolean)
      .sort(function (a, b) { return normKey(a.n) < normKey(b.n) ? -1 : 1; });
    var estilo = (data || []).filter(function (x) {
      return x.s !== slug && x.o === e.o && x.g === e.g && !varSlugs[x.s];
    });
    return { variantes: variantes, estilo: estilo };
  }

  /* Sugestões para a página de favoritos: união das combinações de cada
     favorito, sem repetir e sem sugerir um nome já salvo. Cada sugestão
     carrega o motivo ("variante" | "estilo") e de qual favorito veio. */
  function combinaFavoritos(data, favSlugs, limite) {
    limite = limite || 12;
    var by = indexBySlug(data);
    var edges = variantEdges(data);
    var favSet = {};
    (favSlugs || []).forEach(function (s) { favSet[s] = true; });
    var seen = {}, out = [];
    (favSlugs || []).forEach(function (s) {
      var base = by[s];
      if (!base) return;
      var c = combinaCom(data, s, edges);
      c.variantes.forEach(function (x) {
        if (!favSet[x.s] && !seen[x.s]) {
          seen[x.s] = true;
          out.push({ e: x, motivo: "variante", de: base.n });
        }
      });
      c.estilo.slice(0, 4).forEach(function (x) {
        if (!favSet[x.s] && !seen[x.s]) {
          seen[x.s] = true;
          out.push({ e: x, motivo: "estilo", de: base.n });
        }
      });
    });
    // variantes primeiro (são dado direto), depois estilo
    out.sort(function (a, b) {
      if (a.motivo !== b.motivo) return a.motivo === "variante" ? -1 : 1;
      return normKey(a.e.n) < normKey(b.e.n) ? -1 : 1;
    });
    return out.slice(0, limite);
  }

  function fmt(n) { return n.toLocaleString("pt-BR"); }

  /* Linha de popularidade — contagem verbatim do ranking de 2025 ou a
     linha honesta. NUNCA estima nem interpola número algum. */
  function linhaPopularidade(e) {
    if (e && typeof e.r === "number") {
      return fmt(e.r) + " registros em 2025 — Arpen-Brasil (Portal da Transparência do Registro Civil)";
    }
    return "Sem contagem no ranking de 2025";
  }

  /* Nome do Dia: índice determinístico a partir da data "AAAA-MM-DD".
     Mesma data -> mesmo nome, em qualquer aparelho; datas diferentes
     -> nomes diferentes (hash multiplicativo sobre os dias). */
  function nomeDoDia(data, dataStr) {
    if (!data || !data.length) return null;
    var p = String(dataStr).split("-");
    var dias = Math.floor(Date.UTC(+p[0], +p[1] - 1, +p[2]) / 86400000);
    var h = Math.imul(dias, 2654435761);
    var idx = ((h % data.length) + data.length) % data.length;
    return data[idx];
  }

  function hojeSaoPaulo() {
    try {
      return new Intl.DateTimeFormat("en-CA", {
        timeZone: "America/Sao_Paulo", year: "numeric", month: "2-digit", day: "2-digit"
      }).format(new Date());
    } catch (err) {
      var d = new Date();
      function z(n) { return (n < 10 ? "0" : "") + n; }
      return d.getFullYear() + "-" + z(d.getMonth() + 1) + "-" + z(d.getDate());
    }
  }

  var API = {
    normKey: normKey, variantEdges: variantEdges, combinaCom: combinaCom,
    combinaFavoritos: combinaFavoritos, linhaPopularidade: linhaPopularidade,
    nomeDoDia: nomeDoDia, hojeSaoPaulo: hojeSaoPaulo
  };
  if (typeof module !== "undefined" && module.exports) module.exports = API;
  if (typeof window === "undefined") return;
  window.NB_RECURSOS = API;

  function esc(s) {
    return String(s == null ? "" : s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  }
  function genero(e) { return e.g === "M" ? "Masculino" : "Feminino"; }

  function cardHtml(e) {
    var m = e.m.length > 130 ? e.m.slice(0, 130) + "…" : e.m;
    return '<a class="card" href="/nomes/' + e.s + '/">' +
      '<span><span class="tag">' + esc(e.o) + '</span><span class="tag plain">' + genero(e) + "</span></span>" +
      '<span class="card-title">' + esc(e.n) + "</span>" +
      '<span class="card-ex">' + esc(m) + "</span>" +
      '<span class="card-go">Ver significado →</span></a>';
  }

  document.addEventListener("DOMContentLoaded", function () {
    var DATA = window.NOMES_INDEX || [];

    // ------------------------------------------------ Nome do Dia (home)
    var diaBox = document.getElementById("nome-do-dia");
    if (diaBox && DATA.length) {
      var hoje = hojeSaoPaulo();
      var e = nomeDoDia(DATA, hoje);
      if (e) {
        var partes = hoje.split("-");
        var dataFmt = partes[2] + "/" + partes[1] + "/" + partes[0];
        diaBox.innerHTML =
          '<span class="kicker">Nome do dia · ' + dataFmt + "</span>" +
          '<h2 style="margin-top:14px">Hoje o nome é <span class="hl">' + esc(e.n) + "</span></h2>" +
          '<p class="lede">' + esc(e.m) + "</p>" +
          '<div class="fact-grid">' +
          '<div class="fact"><div class="f-label">Origem</div><div class="f-value">' + esc(e.o) + "</div></div>" +
          '<div class="fact"><div class="f-label">Gênero</div><div class="f-value">' + genero(e) + "</div></div>" +
          '<div class="fact"><div class="f-label">Popularidade</div><div class="f-value" style="font-size:.95rem">' + esc(linhaPopularidade(e)) + "</div></div>" +
          "</div>" +
          '<p><a class="btn" href="/nomes/' + e.s + '/">Ver a história completa de ' + esc(e.n) + " →</a></p>" +
          '<p class="small">O Nome do Dia é o mesmo para todos os visitantes hoje e muda à meia-noite (horário de Brasília) — sem sorteio: é calculado pela data.</p>';
      }
    }

    // --------------------------------------- Combina com… (favoritos)
    var combBox = document.getElementById("fav-combina");
    function renderCombina() {
      if (!combBox) return;
      var favs = (window.NB_FAV && window.NB_FAV.get) ? window.NB_FAV.get() : [];
      if (!favs.length) {
        combBox.innerHTML = '<p class="small">Salve pelo menos um nome e mostramos aqui nomes que combinam com ele — variantes da própria base e nomes do mesmo estilo (mesma origem).</p>';
        return;
      }
      var sugs = combinaFavoritos(DATA, favs, 12);
      if (!sugs.length) {
        combBox.innerHTML = '<p class="small">Nenhuma combinação encontrada na base para os seus favoritos.</p>';
        return;
      }
      combBox.innerHTML = '<div class="cards">' + sugs.map(function (s) {
        var rotulo = s.motivo === "variante"
          ? "Variante de " + s.de + " na base"
          : "Mesmo estilo de " + s.de + " · origem " + s.e.o;
        var m = s.e.m.length > 130 ? s.e.m.slice(0, 130) + "…" : s.e.m;
        return '<div class="card"><span><span class="tag">' + esc(rotulo) + "</span></span>" +
          '<span class="card-title"><a href="/nomes/' + s.e.s + '/">' + esc(s.e.n) + "</a></span>" +
          '<span class="card-ex">' + esc(m) + "</span>" +
          '<span class="card-go"><button class="fav-btn" type="button" data-fav="' + s.e.s + '">Salvar</button></span></div>';
      }).join("") + "</div>" +
        '<p class="small">“Variante” vem do campo de variantes da própria base — são grafias/formas registradas do mesmo nome. “Mesmo estilo” reúne nomes da mesma origem e gênero: é uma sugestão de estilo, não uma variante.</p>';
      combBox.querySelectorAll("[data-fav]").forEach(function (btn) {
        btn.addEventListener("click", function () {
          if (window.NB_FAV) window.NB_FAV.toggle(btn.getAttribute("data-fav"));
          renderCombina();
        });
      });
    }
    if (combBox) {
      renderCombina();
      document.addEventListener("nb-favs-changed", renderCombina);
    }
  });
})();
