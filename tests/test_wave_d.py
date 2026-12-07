# -*- coding: utf-8 -*-
"""Wave D — testes do combinador "Combina com…" (build.py).

Regra sob teste: o matcher só pode devolver
  (a) nomes ligados pelo campo de variantes da base (nos dois sentidos), ou
  (b) nomes da mesma origem E mesmo gênero (rotulados como estilo).
Qualquer outro nome na saída = vazamento de inferência = teste falha.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import build  # noqa: E402

NAMES = build.NAMES
BY_SLUG = build.BY_SLUG


def expected_variant_slugs(e):
    """Conjunto esperado, recalculado direto dos variant_links crus."""
    out = set()
    for x in NAMES:
        if x["slug"] == e["slug"]:
            continue
        if x in e["variant_links"] or e in x["variant_links"]:
            out.add(x["slug"])
    return out


def test_matcher_purity_all_names():
    for e in NAMES:
        var, estilo = build.combina_com(e, max_var=10 ** 6, max_estilo=10 ** 6)
        exp_var = expected_variant_slugs(e)
        got_var = {x["slug"] for x in var}
        assert got_var == exp_var, f"{e['name']}: variantes {got_var} != dados {exp_var}"
        for x in estilo:
            assert x["slug"] != e["slug"], f"{e['name']}: estilo contém o próprio nome"
            assert x["slug"] not in exp_var, f"{e['name']}: {x['name']} é variante, não estilo"
            assert x["origin"] == e["origin"] and x["gender"] == e["gender"], \
                f"{e['name']}: estilo {x['name']} difere em origem/gênero"


def test_known_variant_pair():
    alano = BY_SLUG["alano"]
    assert "Alan" in alano["variants"], "premissa: base lista Alan como variante de Alano"
    var, _ = build.combina_com(alano)
    assert "alan" in {x["slug"] for x in var}, "Alan devia combinar com Alano (variante)"
    # sentido inverso: Alan combina com Alano mesmo se não o listar de volta
    var_a, _ = build.combina_com(BY_SLUG["alan"])
    assert "alano" in {x["slug"] for x in var_a}, "ligação de variante deve ser bidirecional"


def test_rank_spot_pins_unchanged():
    assert build.RANK_COUNTS["helena"] == 28271
    assert build.RANK_COUNTS["ravi"] == 21982
    assert build.RANK_COUNTS["miguel"] == 21654


def test_pages_carry_features():
    home = build.PAGES["index.html"]
    assert 'id="nome-do-dia"' in home, "home sem o bloco Nome do Dia"
    assert "recursos.js" in home
    fav = build.PAGES["favoritos/index.html"]
    assert 'id="fav-combina"' in fav, "favoritos sem a seção Combina com"
    assert "recursos.js" in fav
    daniel = build.PAGES["nomes/daniel/index.html"]
    assert "Combina com Daniel" in daniel
    assert "Mesmo estilo" in daniel
    # rótulo honesto: estilo nunca chamado de variante na mesma frase
    assert "Estes não são variantes" in daniel
    alano = build.PAGES["nomes/alano/index.html"]
    assert "Variantes da mesma família" in alano
    assert 'href="/nomes/alan/"' in alano


def test_page_count_unchanged():
    assert len(NAMES) == 883, len(NAMES)
    assert len(build.PAGES) == 946, len(build.PAGES)


if __name__ == "__main__":
    fns = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for fn in fns:
        fn()
        print("ok -", fn.__name__)
    print(f"TODOS OS {len(fns)} TESTES PYTHON PASSARAM")
