"use strict";
/* Wave D — testes do recursos.js contra o índice real gerado pelo build.
   1) Matcher: só variantes do campo de dados ou mesmo origem+gênero.
   2) Nome do Dia: determinístico por data; muda entre datas.
   3) Popularidade: nome ranqueado mostra a contagem exata; fora do
      ranking, a linha honesta "Sem contagem no ranking de 2025". */
const fs = require("fs");
const path = require("path");
const R = require(path.join(__dirname, "..", "assets", "js", "recursos.js"));

const raw = fs.readFileSync(path.join(__dirname, "..", "assets", "js", "search-index.js"), "utf8");
const DATA = JSON.parse(raw.replace(/^window\.NOMES_INDEX = /, "").replace(/;\s*$/, ""));
const BY = {};
DATA.forEach((e) => { BY[e.s] = e; });

let fails = 0;
function check(cond, msg) {
  if (!cond) { fails++; console.error("FALHOU:", msg); }
}

// ---- 1) pureza do matcher sobre TODOS os nomes
const edges = R.variantEdges(DATA);
for (const e of DATA) {
  const c = R.combinaCom(DATA, e.s, edges);
  for (const v of c.variantes) {
    check(edges[e.s] && edges[e.s][v.s], `${e.n}: ${v.n} sugerido como variante sem estar nos dados`);
    // verificação independente: um dos dois lista o outro no campo "v"
    const direto = (e.v || []).includes(R.normKey(v.n)) || (v.v || []).includes(R.normKey(e.n));
    check(direto, `${e.n}: variante ${v.n} não confirmada no campo de variantes`);
  }
  for (const x of c.estilo) {
    check(x.s !== e.s, `${e.n}: estilo contém o próprio nome`);
    check(x.o === e.o && x.g === e.g, `${e.n}: estilo ${x.n} difere em origem/gênero`);
    check(!(edges[e.s] && edges[e.s][x.s]), `${e.n}: ${x.n} é variante, não estilo`);
  }
}
// par conhecido: Alano <-> Alan
check(R.combinaCom(DATA, "alano", edges).variantes.some((x) => x.s === "alan"),
  "Alan devia ser variante de Alano");
check(R.combinaCom(DATA, "alan", edges).variantes.some((x) => x.s === "alano"),
  "Alano devia ser variante de Alan (bidirecional)");
// favoritos: nunca sugere nome já salvo
const favSug = R.combinaFavoritos(DATA, ["alano", "helena"], 12);
check(favSug.every((s) => s.e.s !== "alano" && s.e.s !== "helena"),
  "combinaFavoritos sugeriu um nome já favorito");
check(favSug.every((s) => s.motivo === "variante" || s.motivo === "estilo"),
  "sugestão de favorito sem motivo rotulado");

// ---- 2) Nome do Dia determinístico
const d1 = R.nomeDoDia(DATA, "2026-12-08");
const d2 = R.nomeDoDia(DATA, "2026-12-08");
check(d1 && d1.s === d2.s, "mesma data deve dar o mesmo nome");
let prev = null, distintos = new Set(), iguaisSeguidos = 0;
for (let i = 0; i < 90; i++) {
  const dt = new Date(Date.UTC(2026, 0, 1 + i)).toISOString().slice(0, 10);
  const e = R.nomeDoDia(DATA, dt);
  distintos.add(e.s);
  if (prev === e.s) iguaisSeguidos++;
  prev = e.s;
}
check(iguaisSeguidos === 0, `nome do dia repetiu em dias seguidos ${iguaisSeguidos}x`);
check(distintos.size >= 80, `esperava >=80 nomes distintos em 90 dias, veio ${distintos.size}`);

// ---- 3) linha de popularidade: exata p/ ranqueado, honesta p/ os demais
let viuRank = false, viuSem = false;
for (let i = 0; i < 365 && !(viuRank && viuSem); i++) {
  const dt = new Date(Date.UTC(2026, 0, 1 + i)).toISOString().slice(0, 10);
  const e = R.nomeDoDia(DATA, dt);
  const linha = R.linhaPopularidade(e);
  if (typeof e.r === "number") {
    viuRank = true;
    check(linha.startsWith(e.r.toLocaleString("pt-BR") + " registros em 2025"),
      `${e.n}: linha deveria abrir com a contagem exata ${e.r}, veio "${linha}"`);
  } else {
    viuSem = true;
    check(linha === "Sem contagem no ranking de 2025",
      `${e.n}: fora do ranking devia mostrar a linha honesta, veio "${linha}"`);
  }
}
check(viuRank && viuSem, "a amostra de 2026 devia conter dia ranqueado e dia sem ranking");
// pins verbatim do ranking 2025
check(R.linhaPopularidade(BY["helena"]).startsWith("28.271 registros em 2025"), "Helena 28271");
check(R.linhaPopularidade(BY["ravi"]).startsWith("21.982 registros em 2025"), "Ravi 21982");
check(R.linhaPopularidade(BY["miguel"]).startsWith("21.654 registros em 2025"), "Miguel 21654");

if (fails) { console.error(fails + " verificações falharam"); process.exit(1); }
console.log("TODOS OS TESTES JS PASSARAM (" + DATA.length + " nomes no índice)");
