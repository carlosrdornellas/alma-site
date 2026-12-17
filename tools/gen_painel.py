#!/usr/bin/env python3
"""Gera painel/, en/painel/ e es/painel/ (painel completo) a partir das páginas principais já traduzidas.
Textos em tools/painel_textos.json; cartões vêm de data/painel.json, data/transicao.json e data/indices_alma.json.
Rodar depois do build_i18n.py: python tools/gen_painel.py"""
import os, re, json
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEC = open(os.path.join(R, 'tools/painel_full.html.txt')).read()
JS = open(os.path.join(R, 'tools/painel_full.js.txt')).read()
TX = json.load(open(os.path.join(R, 'tools/painel_textos.json'), encoding='utf-8'))
META = {
 'pt': dict(title='Painel do setor elétrico brasileiro | ALMA Energia', desc='Três índices que só a ALMA calcula e os principais números do setor elétrico brasileiro: rede e expansão, mercado e preços e a transição energética, com dados abertos da CCEE, do ONS, da ANEEL e do IBGE.', back='Voltar ao site'),
 'en': dict(title='Brazilian power sector dashboard | ALMA Energia', desc='Three indices only ALMA calculates and the key numbers of Brazil’s power sector: grid and expansion, market and prices, and the energy transition, from CCEE, ONS, ANEEL and IBGE open data.', back='Back to the site'),
 'es': dict(title='Panel del sector eléctrico brasileño | ALMA Energia', desc='Tres índices que solo ALMA calcula y los principales números del sector eléctrico brasileño: red y expansión, mercado y precios y la transición energética, con datos abiertos de la CCEE, el ONS, la ANEEL y el IBGE.', back='Volver al sitio'),
}
EXTRA = """.top{padding:24px max(5vw,16px) 8px;background:linear-gradient(180deg,var(--bg2),var(--bg))}.top h1{font-size:clamp(34px,5vw,62px);font-weight:700;max-width:16ch;margin-bottom:16px}
.upd{font-size:13px;color:#7d8b98;display:flex;align-items:center;gap:9px;margin-top:6px}.upd .live{flex:none}
.jump{position:sticky;top:0;z-index:5;background:rgba(17,26,34,.93);backdrop-filter:blur(10px);border-bottom:1px solid var(--line);padding:10px max(5vw,16px)}
.jump .in{display:flex;gap:8px;overflow-x:auto;scrollbar-width:none}
.jump a{flex:none;font-size:14px;text-decoration:none;color:#e3e9ef;border:1px solid rgba(255,255,255,.18);border-radius:999px;padding:7px 14px;display:flex;align-items:center;gap:8px}
.jump a::before{content:"";width:7px;height:7px;border-radius:50%;background:var(--orange)}.jump a:hover{border-color:var(--orange)}
.blk{padding:clamp(44px,6vw,84px) max(5vw,16px)}.blk.ix{background:linear-gradient(180deg,#0a1016,var(--bg2))}
.kick{display:inline-block;font-size:12px;letter-spacing:.12em;text-transform:uppercase;color:var(--orange);font-weight:700;margin-bottom:12px}
.blk h2{font-size:clamp(26px,3.2vw,42px);max-width:24ch;margin-bottom:12px}
.blk .dash{margin-top:28px}
.dash>.grp:first-child,.dash>.duo:first-child>.grp{border-top:0}.dash>.grp+.duo{border-top:1px solid var(--line)}
.grp .gs{padding:4px 22px 0;margin:0 0 14px;font-size:14px;line-height:1.45;color:var(--soft);max-width:72ch}
.grp .kg{border-top:1px solid var(--line)}
.ctab{padding:22px;display:flex;flex-direction:column;justify-content:center;gap:12px;border-top:1px solid var(--line);background:linear-gradient(160deg,rgba(139,184,42,.12),transparent 70%)}
.duo .grp+.ctab{border-left:1px solid var(--line)}
.ctab h4{margin:0;font:600 19px/1.25 Unbounded,sans-serif;color:var(--ink)}.ctab p{margin:0;color:var(--soft);font-size:15px;line-height:1.5}.ctab .btn{align-self:flex-start}
.cta{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:12px 24px;margin-top:18px;padding:16px 22px;border:1px solid rgba(245,130,31,.35);background:rgba(245,130,31,.06);border-radius:16px}
.cta p{margin:0;font-size:15.5px;max-width:70ch}
.ler{color:var(--soft);font-size:15px;max-width:70ch;margin-top:4px}
.end{background:linear-gradient(160deg,#1d2a10,#111a22 60%);padding:clamp(44px,6vw,84px) max(5vw,16px)}
.end .in{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:20px 40px}.end h2{max-width:20ch;margin-bottom:10px}.end p{color:var(--soft);max-width:60ch;margin:0}
.met{padding:24px max(5vw,16px) 40px;background:#0a1016}.met summary{cursor:pointer;color:var(--orange);font-weight:600;font-size:15px}.met p{color:var(--soft);font-size:14px;line-height:1.55;max-width:90ch;margin-top:12px}
@media(max-width:980px){.duo .grp+.ctab{border-left:0}}
@media(max-width:560px){.grp .gs{padding:4px 16px 0}.cta{padding:14px 16px}.ctab{padding:18px 16px}}"""
BASE = 'https://almaenergia.com.br/'
for lang, src, out, up in (('pt', 'index.html', 'painel/index.html', '../'), ('en', 'en/index.html', 'en/painel/index.html', '../../'), ('es', 'es/index.html', 'es/painel/index.html', '../../')):
    s = open(os.path.join(R, src)).read(); t = dict(TX[lang], **META[lang]); t['home'] = '../'
    style = re.search(r'<style>.*?</style>', s, re.S).group(0)
    htmllang = re.search(r'<html lang="([^"]+)"', s).group(1)
    sec = re.sub(r'\{\{(\w+)\}\}', lambda m: t[m.group(1)], SEC)
    js = 'const X=' + json.dumps(TX[lang], ensure_ascii=False) + f";const UP='{up}',HOME='../';\n" + JS
    home = '../'
    alt = ''.join(f'<link rel="alternate" hreflang="{h}" href="{BASE}{p}painel/">' for h, p in (('pt-BR', ''), ('en', 'en/'), ('es', 'es/'))) + f'<link rel="alternate" hreflang="x-default" href="{BASE}painel/">'
    canon = BASE + ('' if lang == 'pt' else lang + '/') + 'painel/'
    langs = ''.join(f'<a href="{up}{p}painel/" hreflang="{h}" lang="{h}"{" aria-current=\"page\"" if h.startswith(lang) else ""}>{n}</a>' for h, p, n in (('pt-BR', '', 'PT'), ('en', 'en/', 'EN'), ('es', 'es/', 'ES')))
    page = f'''<!DOCTYPE html>
<html lang="{htmllang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{t["title"]}</title>
<meta name="description" content="{t["desc"]}">
<link rel="canonical" href="{canon}">
{alt}
<link rel="icon" href="{up}logo.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Unbounded:wght@500;600;700&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
{style}
<style>{EXTRA}</style>
<style>.pbar{{display:flex;align-items:center;justify-content:space-between;gap:16px;padding:18px 0}}.pbar .r{{display:flex;align-items:center;gap:14px;flex-wrap:wrap}}.pbar .back{{color:var(--soft);text-decoration:none;font-size:15px}}.pbar .back:hover{{color:var(--orange)}}.pbar .logo img{{height:44px;width:auto}}.painel{{padding-top:30px}}.pbar{{padding-inline:max(5vw,16px);max-width:none}}.pbar .lang{{display:inline-flex;border:1px solid rgba(255,255,255,.25);border-radius:999px;padding:2px}}.pbar .lang a{{padding:7px 10px;font-size:13px;font-weight:600;color:var(--ink);text-decoration:none;border-radius:999px}}.pbar .lang a[aria-current]{{background:rgba(255,255,255,.14)}}@media(max-width:560px){{.pbar{{flex-direction:column;align-items:flex-start}}.pbar .btn{{display:none}}}}</style>
</head>
<body>
<div class="in pbar"><a class="logo" href="{home}" aria-label="ALMA Energia"><img src="{up}logo.png" alt="ALMA Energia" width="560" height="209"></a><div class="r"><a class="back" href="{home}">← {t["back"]}</a><span class="lang">{langs}</span><a class="btn p" href="{home}#contato">{t["fale"]}</a></div></div>
<main id="conteudo">
{sec}
</main>
<footer><div class="in"><span>ALMA Energia · São Paulo</span><span>© 2026</span></div></footer>
<script>
{{
const $=id=>document.getElementById(id);
{js}
}}
</script>
<script src="/consent.js" defer></script>
<!-- Cloudflare Web Analytics --><script defer src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{{"token": "45a006031901420eaf8e2b27a7061f65"}}'></script><!-- End Cloudflare Web Analytics -->
</body>
</html>
'''
    os.makedirs(os.path.dirname(os.path.join(R, out)), exist_ok=True)
    open(os.path.join(R, out), 'w').write(page)
    print('ok', out)
