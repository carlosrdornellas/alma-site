#!/usr/bin/env python3
"""Gera a seção "No Instagram" (PT/EN/ES) a partir de data/instagram.json.

Uso: python3 tools/insta.py   (na raiz do repositório)
Depois: git add -A && git commit && git push origin main  -> GitHub Pages publica.
"""
import html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGES = {"pt": "index.html", "en": "en/index.html", "es": "es/index.html"}
TXT = {
    "pt": dict(h2="No Instagram",
               lead="As novidades do setor elétrico de cada dia e vídeos sobre como a ALMA ajuda a decidir. Siga",
               nov="Novidades do dia",
               novsub="O que mudou no setor elétrico e o que isso significa para quem decide.",
               vid="Vídeos atuais", veja="Ver no Instagram"),
    "en": dict(h2="On Instagram",
               lead="Each day's power sector news and videos on how ALMA helps you decide. Follow",
               nov="Daily news",
               novsub="What changed in the power sector and what it means for decision makers.",
               vid="Current videos", veja="View on Instagram"),
    "es": dict(h2="En Instagram",
               lead="Las novedades del sector eléctrico de cada día y videos sobre cómo ALMA ayuda a decidir. Siga",
               nov="Novedades del día",
               novsub="Qué cambió en el sector eléctrico y qué significa para quien decide.",
               vid="Videos actuales", veja="Ver en Instagram"),
}
CSS = (".insta h3{font-size:22px;margin:34px 0 4px}.insta .sub{color:var(--soft);margin:0}"
       ".insta .reels{margin-top:18px}.reel.nov .th{aspect-ratio:4/5}"
       ".reels.vids{grid-template-columns:repeat(5,minmax(0,1fr));max-width:none;gap:18px}"
       "@media(max-width:1000px){.reels.vids{grid-template-columns:repeat(3,minmax(0,1fr))}}"
       "@media(max-width:700px){.reels.vids{grid-template-columns:repeat(5,62vw)}}")
CSS_MARK = "/*insta-v2*/"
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


def section(d, lang):
    x = TXT[lang]
    nov = "".join(card(i, lang, "nov") for i in d["novidades"])
    vid = "".join(card(i, lang, "vid") for i in d["videos"])
    return ('<section class="band insta" id="insta"><div class="in">\n'
            f' <h2>{x["h2"]}</h2>\n'
            f' <p class="lead">{x["lead"]} <a href="https://www.instagram.com/almaenergia.br/" target="_blank" rel="noopener">@almaenergia.br</a>.</p>\n'
            f' <h3>{x["nov"]}</h3>\n <p class="sub">{x["novsub"]}</p>\n'
            f' <div class="reels">{nov}</div>\n'
            f' <h3>{x["vid"]}</h3>\n'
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
    pat = re.compile(r'<section class="band insta" id="insta"><div class="in">.*?</div></section>', re.S)
    for lang, rel in PAGES.items():
        p = os.path.join(ROOT, rel)
        s = open(p, encoding="utf-8").read()
        s, n = pat.subn(lambda m: section(d, lang), s, count=1)
        if n != 1:
            sys.exit("seção não encontrada em " + rel)
        if CSS_MARK not in s:
            s = s.replace("</style>", CSS_MARK + CSS + "</style>", 1)
        open(p, "w", encoding="utf-8").write(s)
        print("ok", rel)


if __name__ == "__main__":
    main()
