import os, re, sys, hashlib
from urllib.parse import quote, unquote
import requests

BASE = "https://www.atomsix.com.br"
TESTE = os.environ.get("TESTE", "false") == "true"
S = requests.Session()
S.headers["User-Agent"] = "Mozilla/5.0 (atomsix-case-assets)"

def get(url):
    r = S.get(url, timeout=60)
    return r

def salvar(path, data):
    if os.path.exists(path) and hashlib.md5(open(path, "rb").read()).digest() == hashlib.md5(data).digest():
        return 0
    print(("[teste] mudaria: " if TESTE else "salvo: ") + path)
    if not TESTE:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, "wb").write(data)
    return 1

lista = get(BASE + "/pt-br/projetos").text
# capas: /assets/our-work/New/Thumb Case <Nome> [2].png  (no HTML aparece codificado 2x)
thumbs = {}
for m in re.finditer(r"url=(%2Fassets%2Four-work%2FNew%2FThumb[^&\"]+)", lista):
    caminho = unquote(unquote(m.group(1)))          # /assets/our-work/New/Thumb Case Lula Commerce 2.png
    nome = re.search(r"Thumb Case (.+?)(?: 2)?\.png", caminho)
    if nome:
        thumbs[nome.group(1).split()[0].lower()] = caminho
slugs = set(thumbs) | set(re.findall(r"projetos/([a-z0-9-]+)", lista))
print(f"{len(slugs)} cases candidatos: {sorted(slugs)}")

mudou = 0
for slug in sorted(slugs):
    pag = get(f"{BASE}/pt-br/projetos/{slug}")
    if pag.status_code != 200:
        print(f"{slug}: pagina nao existe ({pag.status_code}), pulado")
        continue
    nomes = sorted(set(re.findall(rf"/assets/single-project/{slug}/(test\d+\.png)", unquote(pag.text))))
    try:
        if slug in thumbs:
            mudou += salvar(f"{slug}/thumb.png", get(BASE + quote(thumbs[slug])).content)
        for n in nomes:
            mudou += salvar(f"{slug}/{n}", get(f"{BASE}/assets/single-project/{slug}/{n}").content)
        print(f"{slug}: {'capa + ' if slug in thumbs else 'sem capa + '}{len(nomes)} telas" + ("" if os.path.isdir(slug) else "  (CASE NOVO)"))
    except Exception as e:
        print(f"ERRO em {slug}: {e}", file=sys.stderr)
print(f"{mudou} arquivos novos ou alterados")
