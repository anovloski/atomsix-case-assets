"""Baixa capas e telas dos cases do site da Atomsix para as pastas do repo.
Pasta = ultimo trecho do link do case (ex.: /pt-br/projetos/drata -> drata/).
Capa = imagem do card na lista -> thumb.png. Telas = imagens da pagina do case -> test01.png, test02.png...
Modo teste (TESTE=true): so imprime o que faria."""
import os, re, sys, hashlib
from urllib.parse import urljoin, urlparse, parse_qs, unquote
import requests
from bs4 import BeautifulSoup

BASE = "https://www.atomsix.com.br"
LISTA = BASE + "/pt-br/projetos"
TESTE = os.environ.get("TESTE", "false") == "true"
S = requests.Session()
S.headers["User-Agent"] = "Mozilla/5.0 (atomsix-case-assets)"

def real_url(src):
    u = urljoin(BASE, src)
    q = parse_qs(urlparse(u).query)
    if "url" in q:                      # next/image: pega o original
        u = urljoin(BASE, unquote(q["url"][0]))
    return u

def imgs(tag):
    out = []
    for im in tag.find_all("img"):
        src = im.get("src") or im.get("data-src")
        if src and not src.startswith("data:"):
            out.append(real_url(src))
    return out

def baixar(url):
    r = S.get(url, timeout=60); r.raise_for_status(); return r.content

def salvar(path, data):
    if os.path.exists(path) and hashlib.md5(open(path, "rb").read()).hexdigest() == hashlib.md5(data).hexdigest():
        return False
    print(("[teste] mudaria: " if TESTE else "salvo: ") + path)
    if not TESTE:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, "wb").write(data)
    return True

html = BeautifulSoup(S.get(LISTA, timeout=60).text, "html.parser")
cases = {}
for a in html.find_all("a", href=True):
    m = re.search(r"/projetos/([a-z0-9-]+)/?$", a["href"])
    if m and m.group(1) not in cases:
        capa = imgs(a)
        if capa:
            cases[m.group(1)] = (urljoin(BASE, a["href"]), capa[0])
print(f"{len(cases)} cases encontrados na lista")

mudou = 0
for slug, (link, capa) in cases.items():
    existe = os.path.isdir(slug)
    try:
        mudou += salvar(f"{slug}/thumb.png", baixar(capa))
        pag = BeautifulSoup(S.get(link, timeout=60).text, "html.parser")
        telas = [u for u in imgs(pag) if u != capa]
        vistos = []
        for u in telas:
            if u not in vistos: vistos.append(u)
        for i, u in enumerate(vistos, 1):
            mudou += salvar(f"{slug}/test{i:02d}.png", baixar(u))
        print(f"{slug}: capa + {len(vistos)} telas" + ("" if existe else "  (CASE NOVO)"))
    except Exception as e:
        print(f"ERRO em {slug}: {e}", file=sys.stderr)
print(f"{mudou} arquivos novos ou alterados")
