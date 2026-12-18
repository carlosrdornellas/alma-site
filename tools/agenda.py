#!/usr/bin/env python3
"""Gera a seção "Agenda do setor" (PT/EN/ES) a partir de data/eventos.json,
logo depois de "Novidades do dia" (#novidades).

Uso: python3 tools/agenda.py   (na raiz do repositório)
Depois: git add -A && git commit && git push origin main  -> GitHub Pages publica.
Eventos já encerrados somem sozinhos no navegador (script no fim da seção).
"""
import datetime as dt, html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGES = {"pt": "index.html", "en": "en/index.html", "es": "es/index.html"}
BOOK = ("https://calendar.google.com/calendar/appointments/schedules/"
        "AcZssZ2Q4_LrBTfJV1EiUqu6V3tPfoVvSx3deu0ZnlZp1OMyDx6uLov-SvxLv8_I7tAA74GdQIupdaXC")
MES = {"pt": "janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro".split(),
       "en": "January February March April May June July August September October November December".split(),
       "es": "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split()}
TXT = {
    "pt": dict(h="Agenda do setor", kick="Próximos eventos",
               lead="Os encontros que vão pautar o setor elétrico em 2027. Onde a ALMA estiver, dá para marcar uma conversa no próprio evento.",
               ali="* Carlos Dornellas pode estar neste evento.", pauta="Boa conversa para levar:", site="Site oficial",
               bt="Vamos conversar no evento?",
               cta="Vai a algum destes eventos? Chegue com a pauta pronta: em 30 minutos a ALMA ajuda a definir o que perguntar e o que levar.",
               ctab="Agende 30 min com a ALMA", conf="Datas conferidas nos sites oficiais em"),
    "en": dict(h="Sector agenda", kick="Upcoming events",
               lead="The meetings that will shape Brazil's power sector in 2027. Where ALMA is attending, you can book a conversation at the event itself.",
               ali="* Carlos Dornellas may attend this event.", pauta="A good topic to bring:", site="Official site",
               bt="Let's meet at the event?",
               cta="Going to one of these events? Arrive with your agenda ready: in 30 minutes ALMA helps you decide what to ask and what to bring.",
               ctab="Book 30 min with ALMA", conf="Dates checked on the official sites on"),
    "es": dict(h="Agenda del sector", kick="Próximos eventos",
               lead="Los encuentros que marcarán el sector eléctrico brasileño en 2027. Donde ALMA esté, se puede agendar una conversación en el propio evento.",
               ali="* Carlos Dornellas puede estar en este evento.", pauta="Buen tema para llevar:", site="Sitio oficial",
               bt="¿Conversamos en el evento?",
               cta="¿Va a alguno de estos eventos? Llegue con la pauta lista: en 30 minutos ALMA le ayuda a definir qué preguntar y qué llevar.",
               ctab="Agende 30 min con ALMA", conf="Fechas verificadas en los sitios oficiales el"),
}
CSS = (".agenda .evs{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:18px;margin-top:26px}"
       ".ev{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:20px 20px 18px;display:flex;flex-direction:column;gap:8px}"
       ".ev.eu{border-color:var(--green);box-shadow:inset 0 3px 0 var(--green)}"
       ".ev .dt{font-family:Unbounded,sans-serif;font-size:15px;color:var(--orange);letter-spacing:.02em}"
       ".ev h3{font-size:17px;margin:0;line-height:1.3}.ev .sub{color:var(--soft);font-size:14px;margin:0}"
       ".ev .lc{font-size:14px;margin:0}.ev .lc::before{content:'\\1F4CD  '}"
       ".ev h3 .ast{color:var(--green);margin-left:3px}.agenda .nota{color:var(--soft);font-size:13px;margin:16px 0 0}"
       ".ev .pp{font-size:14px;margin:0}.ev .pp strong{color:var(--green);font-weight:600}.ev .pt{font-size:14px;margin:4px 0 0;color:var(--soft)}.ev .pt b{color:var(--ink);font-weight:600}"
       ".ev .ac{margin-top:auto;padding-top:10px;display:flex;flex-wrap:wrap;gap:10px;align-items:center}"
       ".ev .ac .btn{font-size:14px;padding:9px 14px}.ev a.of{color:var(--soft);font-size:14px}"
       ".agenda .cta{margin-top:28px;display:flex;flex-wrap:wrap;gap:16px;align-items:center;justify-content:space-between}"
       ".agenda .cta p{margin:0;max-width:720px}.agenda .conf{color:var(--soft);font-size:12px;margin-top:14px}")
CSS_MARK = "/*agenda-v3*/"
OLD_CSS = re.compile(r"/\*agenda-v[12]\*/.*?(?=</style>)", re.S)
JS = ("<script>(function(){var h=new Date().toISOString().slice(0,10),s=document.getElementById('agenda');"
      "if(!s)return;var v=0;s.querySelectorAll('.ev').forEach(function(c){if(c.dataset.fim<h)c.remove();"
      "else if(++v>12)c.remove();});if(!v)s.remove();})();</script>")
MAX = 8
e = lambda s: html.escape(s, quote=True)


def quando(a, b, lang):
    a, b = dt.date.fromisoformat(a), dt.date.fromisoformat(b)
    m = MES[lang]
    if lang == "en":
        if a == b: return f"{m[a.month-1]} {a.day}, {a.year}"
        if a.month == b.month: return f"{m[a.month-1]} {a.day}–{b.day}, {a.year}"
        return f"{m[a.month-1]} {a.day} – {m[b.month-1]} {b.day}, {a.year}"
    de, ate = ("de", "a") if lang == "pt" else ("de", "al")
    if a == b: return f"{a.day} {de} {m[a.month-1]} {de} {a.year}"
    if a.month == b.month: return f"{a.day} {ate} {b.day} {de} {m[a.month-1]} {de} {a.year}"
    return f"{a.day} {de} {m[a.month-1]} {ate} {b.day} {de} {m[b.month-1]} {de} {a.year}"


def card(ev, lang):
    x = TXT[lang]
    if not ev["url"].startswith("https://"):
        sys.exit("link fora do padrão: " + ev["url"])
    eu = ev.get("carlos") is True
    out = [f'<article class="ev{" eu" if eu else ""}" data-fim="{e(ev["fim"])}">',
           f'<span class="dt">{e(quando(ev["inicio"], ev["fim"], lang))}</span>',
           f'<h3>{e(ev["nome"])}{'<span class="ast" aria-hidden="true">*</span>' if ev.get("carlos") is True else ""}</h3><p class="sub">{e(ev["sub"][lang])}</p>',
           f'<p class="lc">{e(ev["cidade"][lang])}</p>']
    if eu:
        cargo = f'<strong>{e(ev["cargo"][lang])}</strong> ' if ev.get("cargo") else ""
        pp = f'<p class="pp">{cargo}{e(ev["papel"][lang])}.</p>' if ev.get("papel") else ""
        out.append(pp)
    out.append(f'<p class="pt"><b>{x["pauta"]}</b> {e(ev["tema"][lang])}.</p><div class="ac">')
    if eu:
        out.append(f'<a class="btn p" href="{BOOK}" target="_blank" rel="noopener">{x["bt"]}</a>')
    out.append(f'<a class="of" href="{e(ev["url"])}" target="_blank" rel="noopener">{x["site"]} ↗</a></div></article>')
    return "".join(out)


def secao(d, lang):
    x = TXT[lang]
    evs = sorted(d["eventos"], key=lambda v: v["inicio"])
    conf = quando(d["conferido"], d["conferido"], lang)
    return ('<section class="band alt agenda" id="agenda"><div class="in">\n'
            f' <p class="kick">{x["kick"]}</p>\n <h2>{x["h"]}</h2>\n'
            f' <p class="lead">{x["lead"]}</p>\n'
            f' <div class="evs">{"".join(card(v, lang) for v in evs)}</div>\n'
            f' <p class="nota">{x["ali"]}</p>\n'
            f' <div class="cta"><p>{x["cta"]}</p><a class="btn p" href="{BOOK}" target="_blank" rel="noopener">{x["ctab"]}</a></div>\n'
            f' <p class="conf">{x["conf"]} {conf}.</p>\n'
            f'</div>{JS}</section>')


def main():
    d = json.load(open(os.path.join(ROOT, "data/eventos.json"), encoding="utf-8"))
    nomes = [v["nome"] for v in d["eventos"]]
    if len(nomes) != len(set(nomes)):
        sys.exit("evento repetido")
    pat_ag = re.compile(r'\n*<section class="band alt agenda" id="agenda"><div class="in">.*?</div><script>.*?</script></section>', re.S)
    pat_nov = re.compile(r'<section class="band insta" id="novidades"><div class="in">.*?</div></section>', re.S)
    for lang, rel in PAGES.items():
        p = os.path.join(ROOT, rel)
        s = open(p, encoding="utf-8").read()
        s = pat_ag.sub("", s)
        s, n = pat_nov.subn(lambda m: m.group(0) + "\n\n" + secao(d, lang), s, count=1)
        if n != 1:
            sys.exit("seção Novidades (#novidades) não encontrada em " + rel)
        s = OLD_CSS.sub("", s)
        if CSS_MARK not in s:
            s = s.replace("</style>", CSS_MARK + CSS + "</style>", 1)
        open(p, "w", encoding="utf-8").write(s)
        print("ok", rel)


if __name__ == "__main__":
    main()
