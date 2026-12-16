#!/usr/bin/env python3
"""Gera painel/, en/painel/ e es/painel/ (painel completo) a partir das páginas principais já traduzidas.
Rodar depois do build_i18n.py: python tools/gen_painel.py"""
import os, re
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEC = open(os.path.join(R, 'tools/painel_full.html.txt')).read()
JS = open(os.path.join(R, 'tools/painel_full.js.txt')).read()
TX = {
 'pt': dict(title='Painel do setor elétrico brasileiro | ALMA Energia', desc='Painel gerencial com os principais números do setor elétrico brasileiro, por segmento, atualizado com dados abertos da CCEE, do ONS e da ANEEL.',
            back='Voltar ao site', cta='Fale com a ALMA', h2='O setor elétrico em números', bar='Painel ALMA · Setor elétrico brasileiro',
            lead='Os indicadores que pesam no bolso de quem gera, consome ou investe em energia, com a leitura da ALMA. Atualizados todo mês com dados abertos da CCEE, do ONS e da ANEEL.'),
 'en': dict(title='Brazilian power sector dashboard | ALMA Energia', desc='Executive dashboard with the key numbers of Brazil’s power sector, by segment, updated from CCEE, ONS and ANEEL open data.',
            back='Back to the site', cta='Talk to ALMA', h2='Brazil’s power sector in numbers', bar='ALMA Dashboard · Brazilian power sector',
            lead='The indicators that hit the bottom line of those who generate, consume or invest in energy, with ALMA’s reading. Updated monthly from CCEE, ONS and ANEEL open data.'),
 'es': dict(title='Panel del sector eléctrico brasileño | ALMA Energia', desc='Panel gerencial con los principales números del sector eléctrico brasileño, por segmento, actualizado con datos abiertos de la CCEE, del ONS y de la ANEEL.',
            back='Volver al sitio', cta='Hable con ALMA', h2='El sector eléctrico en números', bar='Panel ALMA · Sector eléctrico brasileño',
            lead='Los indicadores que pesan en el bolsillo de quien genera, consume o invierte en energía, con la lectura de ALMA. Actualizados cada mes con datos abiertos de la CCEE, del ONS y de la ANEEL.'),
}
BASE = 'https://almaenergia.com.br/'
for lang, src, out, up in (('pt', 'index.html', 'painel/index.html', '../'), ('en', 'en/index.html', 'en/painel/index.html', '../../'), ('es', 'es/index.html', 'es/painel/index.html', '../../')):
    s = open(os.path.join(R, src)).read(); t = TX[lang]
    style = re.search(r'<style>.*?</style>', s, re.S).group(0)
    htmllang = re.search(r'<html lang="([^"]+)"', s).group(1)
    sec = SEC.replace('<h2>O setor elétrico em números</h2>', f'<h2>{t["h2"]}</h2>')
    sec = re.sub(r'<p class="lead">.*?</p>', f'<p class="lead">{t["lead"]}</p>', sec, count=1, flags=re.S)
    sec = sec.replace('Painel ALMA · Setor elétrico brasileiro', t['bar'])
    js = JS.replace("fetch((L==='pt'?'':'../')+'data/painel.json'", f"fetch('{up}data/painel.json'")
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
<style>.pbar{{display:flex;align-items:center;justify-content:space-between;gap:16px;padding:18px 0}}.pbar .r{{display:flex;align-items:center;gap:14px;flex-wrap:wrap}}.pbar .back{{color:var(--soft);text-decoration:none;font-size:15px}}.pbar .back:hover{{color:var(--orange)}}.pbar .logo img{{height:44px;width:auto}}.painel{{padding-top:30px}}.pbar{{padding-inline:max(5vw,16px);max-width:none}}.pbar .lang{{display:inline-flex;border:1px solid rgba(255,255,255,.25);border-radius:999px;padding:2px}}.pbar .lang a{{padding:7px 10px;font-size:13px;font-weight:600;color:var(--ink);text-decoration:none;border-radius:999px}}.pbar .lang a[aria-current]{{background:rgba(255,255,255,.14)}}@media(max-width:560px){{.pbar{{flex-direction:column;align-items:flex-start}}.pbar .btn{{display:none}}}}</style>
</head>
<body>
<div class="in pbar"><a class="logo" href="{home}" aria-label="ALMA Energia"><img src="{up}logo.png" alt="ALMA Energia" width="560" height="209"></a><div class="r"><a class="back" href="{home}">← {t["back"]}</a><span class="lang">{langs}</span><a class="btn p" href="{home}#contato">{t["cta"]}</a></div></div>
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
