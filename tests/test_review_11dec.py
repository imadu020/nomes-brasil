# -*- coding: utf-8 -*-
"""Revisão 11 dez 2026 — regressões dos defeitos encontrados e corrigidos."""
import html
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import build  # noqa: E402
from data_names import NAMES as RAW  # noqa: E402


def test_restored_canonical_names():
    # "grafia" no meio do significado derrubava estes quatro nomes.
    for slug in ("beatriz", "isis", "stella", "maria-luiza"):
        assert slug in build.BY_SLUG, slug
    assert build.BY_SLUG["isis"]["origin"] == "Egípcio"
    assert len(build.NAMES) == 887 and len(build.ORIGINS) == 26


def test_famous_field_repair():
    assert build.BY_SLUG["afonso"]["famous"].startswith("D. Afonso Henriques")
    assert build.BY_SLUG["lisias"]["famous"] == ""
    assert "biblico" in build.BY_SLUG["lisias"]["tags"]
    assert sum(1 for e in build.NAMES if e["famous"]) == 27


def test_dropped_spellings_searchable():
    searchable = {e["slug"] for e in build.NAMES}
    for e in build.NAMES:
        for v in e["variants"]:
            searchable.add(build.slugify(v))
    missing = {r[0].strip() for r in RAW
               if build.slugify(r[0].strip()) not in searchable}
    # Só Maysson (Mason) e Anice (Inês/Agnes): o nome-base não existe na
    # base, então não há página honesta para onde apontar a grafia.
    assert missing == {"Maysson", "Anice"}, missing


def test_no_self_variants():
    for e in build.NAMES:
        assert all(build.slugify(v) != e["slug"] for v in e["variants"]), e["name"]


def test_seo_lengths_all_pages():
    for path, page in build.PAGES.items():
        title = html.unescape(re.search(r"<title>(.*?)</title>", page).group(1))
        desc = html.unescape(
            re.search(r'<meta name="description" content="(.*?)"', page).group(1))
        assert len(title) <= 60, (path, len(title), title)
        assert 140 <= len(desc) <= 160, (path, len(desc), desc)


def test_pt_grammar_and_halal_screen():
    tudo = " ".join(build.PAGES.values())
    assert not re.search(r"origem (grego|hebraico|germânico|português|basco|russo|egípcio)\b", tudo)
    assert not re.search(r"(?<!\d)1 nomes", tudo)
    assert not re.search(r"numerolog|astrolog|horóscop|tarot|sorteios", tudo, re.I)
    assert "mais buscados" not in tudo  # o ranking é de registros, não buscas


def test_sitemap_exact():
    sm = re.findall(r"<loc>https://nomes-brasil\.pages\.dev(.*?)</loc>",
                    open(os.path.join(build.ROOT, "sitemap.xml")).read())
    pages = {"/" if p == "index.html" else "/" + p.replace("index.html", "")
             for p in build.PAGES if p != "404.html"}
    assert set(sm) == pages and len(sm) == 950


if __name__ == "__main__":
    fns = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for fn in fns:
        fn()
        print("ok -", fn.__name__)
    print(f"TODOS OS {len(fns)} TESTES DA REVISÃO PASSARAM")
