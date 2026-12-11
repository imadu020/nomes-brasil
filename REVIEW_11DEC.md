# Nomes do Brasil — Revisão profunda 11 dez 2026 (fila #62)

Site: https://nomes-brasil.pages.dev · verde-Brasil #009739, branco puro, PT-BR.
Método: inventário recalculado da base, teste de estranho PC (1280px) + móvel
(390px) em Chromium headless com capturas, busca/filtros executados contra o
índice real, auditoria de verdade/halal, concorrência (significados.com.br e
congêneres — a maioria vende numerologia/personalidade/signo; aqui, nunca).

## Cobertura exata (recalculada, não copiada)
- Base bruta: 1.139 registros → **887 nomes canônicos** com página própria
  (406 femininos, 481 masculinos), **26 origens**, letras A–Z sem Q.
- 951 páginas geradas (incl. 404), **950 URLs no sitemap** (= páginas menos 404).
- Listas: bíblicos 174 · curtos (≤5 letras) 252 · compostos 33 ·
  femininos 406 · masculinos 481 · em alta (ranking Arpen-Brasil 2025).
- Ranking 2025 conferido contra a imprensa/Arpen: Helena 28.271, Ravi 21.982,
  Miguel 21.654, Maitê 20.677, Cecília 20.378 — batem.
- Significados: amostra verificada (Helena, Ravi, Maitê, Beatriz, Ísis, Gael,
  Iara, Kléber, Dorival, Agnaldo) — etimologia consagrada; origem debatida é
  dita debatida. Ailton tinha etimologia sem fonte ("cidade do rio") →
  rebaixado para "etimologia incerta".

## Defeitos encontrados e corrigidos
1. **Beatriz, Ísis, Stella e Maria Luiza não tinham página.** O detector de
   grafias derrubava qualquer nome cujo significado mencionasse "grafia" no
   meio do texto. Ísis é top-10 feminino de 2025 e aparecia no ranking sem
   link nem significado. Detector agora só olha o início do significado;
   origem egípcia entrou (26ª). 883 → 887 nomes.
2. **105 grafias da base eram invisíveis para a busca** (Aleksandro, Brunna,
   Maycon, Allane…). Grafias sem página agora são ligadas como variantes
   buscáveis do nome canônico citado, seguindo cadeias (Allicia→Alícia→Alice,
   Maycon→Michael→Miguel). Restam 2 sem destino honesto: Maysson (Mason) e
   Anice (Inês/Agnes) — o nome-base não existe na base.
3. **Campos trocados:** 20 famosos estavam no campo de tags (nunca exibidos —
   Pelé, Leonardo da Vinci, Anita Garibaldi…) e Lísias exibia "biblico" como
   se fosse uma pessoa. Reparo no carregamento: 27 famosos exibidos, bíblicos
   173 → 174.
4. **452 "variantes" eram o próprio nome** (chips inúteis). Removidas; a busca
   já ignora acentos.
5. **SEO fora da régua em massa:** 890 títulos >60 caracteres, 783 descrições
   fora de 140–160. Novos modelos + `fit_desc` com assert no build: hoje
   **0 títulos >60 e 0 descrições fora da faixa, nas 951 páginas**.
6. **Gramática PT:** "origem grego/hebraico/latim" em todo o site → adjetivo
   feminino correto (grega, hebraica, latina… mapa das 26 origens);
   "1 nomes" corrigido.
7. **Verdade:** "Femininos mais buscados" era o ranking de registros →
   "mais registrados em 2025". "Etimologia verificada" (cada nome) suavizado
   para "etimologia dos dicionários". Privacidade afirmava estatísticas que
   não existem (sem GA instalado) → texto honesto.
8. **Halal:** nenhum conteúdo de numerologia/astrologia/signo/tarot/sorte no
   site (varredura = 0). O cartão da rede para a roleta dizia "sorteios" →
   removido. Concorrentes que vendem numerologia foram rejeitados como ideia.
9. **Móvel:** grade de cartões estourava a 320px (mínimo 300px > coluna);
   alvos <44px (nav, A–Z, tags, selects, favorito); cabeçalho móvel com 3
   linhas de nav → uma linha rolável; entradas ≥16px já ok.
10. **Contraste:** texto branco sobre #009739 ≈ 3,6:1 → botões em verde-tinta
    #00682B. Animação de entrada com opacity:0 deixava o herói invisível em
    captura/print → removida (só transições de hover, reduced-motion ok).
11. **Busca:** "maria-clara" não encontrava Maria Clara (hífen); "luiza"
    punha Maria Luiza antes de Luísa. Hífen/espaço normalizados e grafia
    exata de variante sobe no ranking. Filtros gênero×origem×letra exatos
    (F+grega=83, Q=0 honesto).

## Anúncios
Slots rotulados no lugar (page-top, page-bottom, home-after-trending,
name-mid, list-mid), **chaves vazias** — site sem registro Adsterra no
inventário da frota; nenhuma chave inventada, sem popunder/social bar,
sem Smartlink (sem URL real). Registro + chaves = passo de console devido.

## Testes
- `tests/test_wave_d.py` (5) · `tests/test_recursos.js` (887 nomes) ·
  `tests/test_review_11dec.py` (7, novo — regressões desta revisão). Todos passam.
- Capturas PC/móvel conferidas a olho: herói, busca, nome do dia, página Ísis.

## Adiados / devidos (honesto)
- Maysson e Anice sem página nem destino de busca (nome-base ausente da base).
- Adsterra (registro + chaves), GA4, GSC/Bing submissão — console do dono.
- IndexNow: chave existe; submissão após o deploy desta revisão.
- Base de 887 nomes é menor que a dos incumbentes (milhares) — crescer nome a
  nome com verificação, nunca enchendo com grafias duplicadas.
