#!/usr/bin/env python3
"""Gera as seções do Instagram (PT/EN/ES) a partir de data/instagram.json:
"Novidades do dia" logo depois dos três índices e "Vídeos atuais" perto de Na mídia.

Uso: python3 tools/insta.py   (na raiz do repositório)
Depois: git add -A && git commit && git push origin main  -> GitHub Pages publica.
"""
import html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGES = {"pt": "index.html", "en": "en/index.html", "es": "es/index.html"}
TXT = {
    "pt": dict(nov="Novidades do dia",
               novlead="O que mudou no setor elétrico e o que isso significa para quem decide. Todo dia no",
               vid="Vídeos atuais",
               vidlead="Vídeos curtos sobre como a ALMA ajuda a decidir. Siga",
               veja="Ver no Instagram"),
    "en": dict(nov="Daily news",
               novlead="What changed in the power sector and what it means for decision makers. Every day on",
               vid="Current videos",
               vidlead="Short videos on how ALMA helps you decide. Follow",
               veja="View on Instagram"),
    "es": dict(nov="Novedades del día",
               novlead="Qué cambió en el sector eléctrico y qué significa para quien decide. Todos los días en",
               vid="Videos actuales",
               vidlead="Videos cortos sobre cómo ALMA ayuda a decidir. Siga",
               veja="Ver en Instagram"),
}
CSS = (".insta .reels{margin-top:22px}.reel.nov .th{aspect-ratio:4/5}"
       ".reels.vids{grid-template-columns:repeat(5,minmax(0,1fr));max-width:none;gap:18px}"
       "@media(max-width:1000px){.reels.vids{grid-template-columns:repeat(3,minmax(0,1fr))}}"
       "@media(max-width:700px){.reels.vids{grid-template-columns:repeat(5,62vw)}}")
CSS_MARK = "/*insta-v3*/"
OLD_CSS = re.compile(r"/\*insta-v2\*/\.insta h3\{.*?\(5,62vw\)\}\}", re.S)
OK_URL = re.compile(r"^https://www\.instagram\.com/(p|reel)/[A-Za-z0-9_-]+/$")

e = lambda s: html.escape(s, quote=True)


def card(item, lang, kind):
    if not OK_URL.match(item["url"]):
        sys.exit("link fora do padrão: " + item["url"])
    pre = "" if lang == "pt" else "../"
    if not os.path.exists(os.path.join(ROOT, item["img"])):
        sys.exit("imagem não encontrada: " + item["img"])
    if kind == "nov":
        small, cls, w, h, icon = item["data"][lang], "reel nov", 478, 597, ""
    else:
        small, cls, w, h, icon = item["tema"][lang], "reel", 336, 479, '<i aria-hidden="true">▶</i>'
    t = item["titulo"][lang]
    return (f'<a class="{cls}" href="{e(item["url"])}" target="_blank" rel="noopener" aria-label="{e(t)} ({TXT[lang]["veja"]})">'
            f'<span class="th"><img src="{pre}{e(item["img"])}" alt="" width="{w}" height="{h}" loading="lazy">{icon}</span>'
            f'<small>{e(small)}</small><span class="rt">{e(t)}</span></a>')


IG = '<a href="https://www.instagram.com/almaenergia.br/" target="_blank" rel="noopener">@almaenergia.br</a>'


def sec_novidades(d, lang):
    x = TXT[lang]
    nov = "".join(card(i, lang, "nov") for i in d["novidades"])
    return ('<section class="band insta" id="novidades"><div class="in">\n'
            f' <h2>{x["nov"]}</h2>\n'
            f' <p class="lead">{x["novlead"]} {IG}.</p>\n'
            f' <div class="reels">{nov}</div>\n'
            '</div></section>')


def sec_videos(d, lang):
    x = TXT[lang]
    vid = "".join(card(i, lang, "vid") for i in d["videos"])
    return ('<section class="band insta" id="insta"><div class="in">\n'
            f' <h2>{x["vid"]}</h2>\n'
            f' <p class="lead">{x["vidlead"]} {IG}.</p>\n'
            f' <div class="reels vids">{vid}</div>\n'
            '</div></section>')


def check(d):
    urls = [i["url"] for i in d["novidades"] + d["videos"]]
    if len(urls) != len(set(urls)):
        sys.exit("link repetido")
    temas = [i["tema"]["pt"].lower() for i in d["videos"]]
    if len(temas) != len(set(temas)):
        sys.exit("tema de vídeo repetido")


def main():
    d = json.load(open(os.path.join(ROOT, "data/instagram.json"), encoding="utf-8"))
    check(d)
    # Novidades: logo depois da seção dos três índices (#painel). Vídeos: seção #insta, perto de Na mídia.
    pat_nov = re.compile(r'\n*<section class="band insta" id="novidades"><div class="in">.*?</div></section>', re.S)
    pat_painel = re.compile(r'<section class="band painel" id="painel"><div class="in">.*?</div></section>', re.S)
    pat_vid = re.compile(r'<section class="band insta" id="insta"><div class="in">.*?</div></section>', re.S)
    for lang, rel in PAGES.items():
        p = os.path.join(ROOT, rel)
        s = open(p, encoding="utf-8").read()
        s = pat_nov.sub("", s)
        s, n = pat_painel.subn(lambda m: m.group(0) + "\n\n" + sec_novidades(d, lang), s, count=1)
        if n != 1:
            sys.exit("seção dos índices (#painel) não encontrada em " + rel)
        s, n = pat_vid.subn(lambda m: sec_videos(d, lang), s, count=1)
        if n != 1:
            sys.exit("seção de vídeos (#insta) não encontrada em " + rel)
        s = OLD_CSS.sub("", s)
        if CSS_MARK not in s:
            s = s.replace("</style>", CSS_MARK + CSS + "</style>", 1)
        open(p, "w", encoding="utf-8").write(s)
        print("ok", rel)


if __name__ == "__main__":
    main()
