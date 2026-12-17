#!/usr/bin/env python3
"""Gera data/transicao.json: seção Transição energética do painel.
Mesmo estilo e formato de cartão de tools/painel.py. Uso: python tools/transicao.py [saida.json]

Cada indicador tem uma coleta automática. Se a coleta falhar, o cartão usa o valor conferido à mão
em tools/transicao_base.json (marcado origem='base', com a data da conferência), ou o último valor
já publicado em data/transicao.json. Nada aqui publica nada: só escreve o json.
"""
import io, json, os, subprocess, sys, time, datetime as dt, urllib.request, functools
import pandas as pd

ONS = 'https://ons-aws-prod-opendata.s3.amazonaws.com/dataset'
ANEEL = 'https://dadosabertos.aneel.gov.br'
SIDRA = 'https://apisidra.ibge.gov.br/values'
UA = {'User-Agent': 'alma-site-painel/1.0 (+https://almaenergia.com.br)'}
MES = {'pt': 'jan fev mar abr mai jun jul ago set out nov dez'.split(),
       'en': 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split(),
       'es': 'ene feb mar abr may jun jul ago sep oct nov dic'.split()}
AQUI = os.path.dirname(os.path.abspath(__file__))
CACHE = os.environ.get('TRANSICAO_CACHE')  # pasta opcional com arquivos já baixados (teste local)

# Salário mínimo nacional (decreto anual). Atualizar todo janeiro.
SALARIO_MINIMO = {2023: 1320, 2024: 1412, 2025: 1518, 2026: 1621}

def get(url, tries=4):
    if CACHE:
        f = os.path.join(CACHE, url.rsplit('/', 1)[-1])
        if os.path.exists(f): return open(f, 'rb').read()
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=300) as r:
                return r.read()
        except Exception:
            if i == tries - 1:
                r = subprocess.run(['curl', '-sfL', '--retry', '3', '-m', '600', '-A', UA['User-Agent'], url], capture_output=True)
                if r.returncode == 0: return r.stdout
                raise
            time.sleep(5 * (i + 1))

def ckan(acao, **q):
    qs = '&'.join(f'{k}={urllib.request.quote(str(v))}' for k, v in q.items())
    return json.loads(get(f'{ANEEL}/api/3/action/{acao}?{qs}'))['result']

def fmt(x, nd=1, lang='pt'):
    s = f'{x:,.{nd}f}'
    return s if lang == 'en' else s.replace(',', '§').replace('.', ',').replace('§', '.')
def mlabel(d, lang): return f'{MES[lang][d.month-1]}. {d.year}' if lang != 'en' else f'{MES[lang][d.month-1]} {d.year}'
def sig(x, lang='pt'): return ('+' if x >= 0 else '−') + fmt(abs(x), 1, lang)
def three(fn): return {l: fn(l) for l in ('pt', 'en', 'es')}
def ate(d): return three(lambda l: {'pt': '12 meses até ', 'en': '12 months through ', 'es': '12 meses hasta '}[l] + mlabel(d, l))

hoje = dt.date.today()
kpis, erros = [], []

def kpi(fn):
    try: kpis.append(fn())
    except Exception as e: erros.append(f'{fn.__name__}: {e!r}')

def meses_fechados(n):
    d, out = hoje.replace(day=1), []
    while len(out) < n:
        d = (d - dt.timedelta(days=1)).replace(day=1)
        out.append(d)
    return sorted(out)

# ---------------------------------------------------------------- Eixo 1: descarbonização
@functools.lru_cache(None)
def geracao_mensal():
    """Geração do SIN por mês (ONS, geração por usina, inclui a estimativa de MMGD), em MWh."""
    linhas = []
    for m in meses_fechados(24):
        u = f'{ONS}/geracao_usina_2_ho/GERACAO_USINA-2_{m.year}_{m.month:02d}.parquet'
        try: x = pd.read_parquet(io.BytesIO(get(u, 2)), columns=['nom_tipousina', 'nom_tipocombustivel', 'cod_modalidadeoperacao', 'val_geracao'])
        except Exception: continue
        v = pd.to_numeric(x.val_geracao, errors='coerce').fillna(0)  # vem como texto em alguns meses
        ren = x.nom_tipousina.isin(['HIDROELÉTRICA', 'FOTOVOLTAICA', 'EOLIELÉTRICA']) | (x.nom_tipocombustivel == 'Biomassa')
        es = x.nom_tipousina.isin(['FOTOVOLTAICA', 'EOLIELÉTRICA'])
        gd = x.cod_modalidadeoperacao == 'Pequenas Usinas (MMGD)'
        linhas.append(dict(mes=pd.Timestamp(m), tot=v.sum(), ren=v[ren].sum(), es=v[es].sum(), gd=v[gd].sum()))
    g = pd.DataFrame(linhas).set_index('mes').sort_index()
    if len(g) < 12: raise RuntimeError(f'só {len(g)} meses de geração do ONS')
    return g

def soma12(g, col, fim=None):
    a = g.iloc[-12:] if fim is None else g.iloc[-24:-12]
    return a[col].sum() / a.tot.sum() * 100

def renovaveis():
    g = geracao_mensal(); ult = g.index.max()
    v, es = soma12(g, 'ren'), soma12(g, 'es')
    b = soma12(g, 'ren', 'ant') if len(g) >= 24 else None
    serie = [[str(d.date()), round(float(r.ren / r.tot * 100), 2)] for d, r in g.iloc[-12:].iterrows()]
    return dict(id='renovaveis', dir=(1 if b is None or v >= b else -1), serie=serie, un='%', nd=1, tipo='linha', fonte='ONS', ref=str(ult.date()),
        valor=three(lambda l: fmt(v, 1, l) + '%'),
        rotulo=three(lambda l: {'pt': 'Renováveis na geração do SIN', 'en': 'Renewables in SIN generation', 'es': 'Renovables en la generación del SIN'}[l]),
        delta=three(lambda l: {'pt': f'eólica e solar: {fmt(es,1,l)}%', 'en': f'wind and solar: {fmt(es,1,l)}%', 'es': f'eólica y solar: {fmt(es,1,l)}%'}[l]
                    + ('' if b is None else {'pt': f'; {sig(v-b,l)} p.p. sobre os 12 meses anteriores', 'en': f'; {sig(v-b,l)} pp vs. prior 12 months', 'es': f'; {sig(v-b,l)} p.p. sobre los 12 meses anteriores'}[l])),
        leitura=three(lambda l: {'pt': 'Hidrelétrica, eólica, solar e biomassa, com a MMGD. Cai em ano seco, quando as térmicas ligam.',
                                 'en': 'Hydro, wind, solar and biomass, including distributed generation. It falls in dry years, when thermal plants run.',
                                 'es': 'Hidro, eólica, solar y biomasa, con la generación distribuida. Cae en año seco, cuando se encienden las térmicas.'}[l]),
        periodo=ate(ult))

def mmgd_ger():
    g = geracao_mensal(); ult = g.index.max()
    v = soma12(g, 'gd'); twh = g.iloc[-12:].gd.sum() / 1e6; um = g.gd.iloc[-1] / g.tot.iloc[-1] * 100
    serie = [[str(d.date()), round(float(r.gd / r.tot * 100), 2)] for d, r in g.iloc[-12:].iterrows()]
    return dict(id='mmgd_ger', dir=1, serie=serie, un='%', nd=1, tipo='barra', fonte='ONS', ref=str(ult.date()),
        valor=three(lambda l: fmt(v, 1, l) + '%'),
        rotulo=three(lambda l: {'pt': 'Micro e minigeração na geração do SIN', 'en': 'Distributed generation share of SIN output', 'es': 'Micro y minigeneración en la generación del SIN'}[l]),
        delta=three(lambda l: {'pt': f'{fmt(twh,1,l)} TWh em 12 meses; {fmt(um,1,l)}% em {mlabel(ult,l)}', 'en': f'{fmt(twh,1,l)} TWh in 12 months; {fmt(um,1,l)}% in {mlabel(ult,l)}', 'es': f'{fmt(twh,1,l)} TWh en 12 meses; {fmt(um,1,l)}% en {mlabel(ult,l)}'}[l]),
        leitura=three(lambda l: {'pt': 'Painéis solares em telhados, comércios e pequenas usinas. É a parte da transição feita pelo próprio consumidor, sem leilão nem grande obra.',
                                 'en': 'Solar panels on rooftops, shops and small plants. It is the part of the transition that consumers build themselves, with no auction or major project.',
                                 'es': 'Paneles solares en techos, comercios y pequeñas plantas. Es la parte de la transición que hace el propio consumidor, sin subasta ni gran obra.'}[l]),
        periodo=ate(ult))

# ---------------------------------------------------------------- Eixo 3: tarifas
@functools.lru_cache(None)
def ipca12():
    """IPCA, variação acumulada em 12 meses (SIDRA 7060, variável 2265): índice geral e energia elétrica residencial."""
    r = json.loads(get(f'{SIDRA}/t/7060/n1/all/v/2265/p/last%2013/c315/all'))[1:]
    d = pd.DataFrame(r)
    d = d[d.D4N.str.contains('Índice geral|Energia elétrica residencial', regex=True)]
    d['mes'] = pd.to_datetime(d.D3C, format='%Y%m'); d['v'] = pd.to_numeric(d.V, errors='coerce')
    t = d.pivot_table(index='mes', columns=d.D4N.str.contains('Energia').map({True: 'energia', False: 'ipca'}), values='v').dropna()
    if t.empty: raise RuntimeError('SIDRA sem energia elétrica residencial')
    return t

def tarifa_ipca():
    t = ipca12(); ult = t.index.max(); e, i = t.energia.iloc[-1], t.ipca.iloc[-1]; v = round(e, 1) - round(i, 1)  # conta fecha com os números mostrados
    serie = [[str(d.date()), round(float(r.energia - r.ipca), 2)] for d, r in t.iloc[-12:].iterrows()]
    return dict(id='tarifa_ipca', dir=-1 if v < 0 else 1, serie=serie, un='p.p.', nd=1, tipo='barra', fonte='IBGE', ref=str(ult.date()),
        valor=three(lambda l: sig(v, l) + (' p.p.' if l != 'en' else ' pp')),
        rotulo=three(lambda l: {'pt': 'Conta de luz das famílias contra a inflação', 'en': 'Household power bill vs. inflation', 'es': 'Cuenta de luz de las familias frente a la inflación'}[l]),
        delta=three(lambda l: {'pt': f'conta de luz {sig(e,l)}%, IPCA {sig(i,l)}%', 'en': f'power bill {sig(e,l)}%, IPCA {sig(i,l)}%', 'es': f'cuenta de luz {sig(e,l)}%, IPCA {sig(i,l)}%'}[l]),
        leitura=three(lambda l: {'pt': 'Negativo quer dizer conta de luz subindo menos que a inflação. Mede o que a família paga, com bandeira e impostos; por isso difere da tarifa homologada.',
                                 'en': 'Negative means power bills rising less than inflation. It tracks what households pay, flags and taxes included, so it differs from the approved tariff.',
                                 'es': 'Negativo quiere decir factura de luz subiendo menos que la inflación. Mide lo que paga la familia, con bandera e impuestos; por eso difiere de la tarifa homologada.'}[l]),
        periodo=ate(ult))

def sobrecusto():
    t = ipca12(); ult = t.index.max(); e = t.energia.iloc[-1]; a = ult.year
    if a not in SALARIO_MINIMO or a - 1 not in SALARIO_MINIMO: raise RuntimeError(f'salário mínimo de {a} não cadastrado')
    s = (SALARIO_MINIMO[a] / SALARIO_MINIMO[a - 1] - 1) * 100; v = round(e, 1) - round(s, 1)  # conta fecha com os números mostrados
    return dict(id='sobrecusto', dir=-1 if v < 0 else 1, fonte='IBGE e decreto do salário mínimo', ref=str(ult.date()),
        valor=three(lambda l: sig(v, l) + (' p.p.' if l != 'en' else ' pp')),
        rotulo=three(lambda l: {'pt': 'Conta de luz contra o salário mínimo', 'en': 'Power bill vs. minimum wage', 'es': 'Cuenta de luz frente al salario mínimo'}[l]),
        delta=three(lambda l: {'pt': f'conta de luz {sig(e,l)}%, salário mínimo {sig(s,l)}% (R$ {fmt(SALARIO_MINIMO[a],0,l)})', 'en': f'power bill {sig(e,l)}%, minimum wage {sig(s,l)}% (R$ {fmt(SALARIO_MINIMO[a],0,l)})', 'es': f'cuenta de luz {sig(e,l)}%, salario mínimo {sig(s,l)}% (R$ {fmt(SALARIO_MINIMO[a],0,l)})'}[l]),
        leitura=three(lambda l: {'pt': 'Negativo quer dizer que a conta pesa menos no orçamento de quem ganha o mínimo.',
                                 'en': 'Negative means the bill weighs less on minimum-wage budgets.',
                                 'es': 'Negativo quiere decir que la factura pesa menos para quien gana el mínimo.'}[l]),
        periodo=ate(ult))

# ---------------------------------------------------------------- Eixo 4: integração
def continuidade():
    """DEC e FEC do Brasil, ano fechado (ANEEL, indicadores coletivos de continuidade).
    A CONFIRMAR NO ACTIONS: nome do conjunto e das colunas (o portal não abre a partir daqui).
    Se a base não trouxer o número de consumidores por conjunto, cai no valor da base conferida."""
    pk = ckan('package_search', q='DEC FEC continuidade', rows=5)['results']
    pk = [p for p in pk if 'continuidade' in p['name']]
    if not pk: raise RuntimeError('conjunto de continuidade não encontrado')
    res = [r for r in pk[0]['resources'] if r.get('format', '').lower() in ('csv', 'parquet')]
    r = sorted(res, key=lambda r: r.get('last_modified') or '')[-1]
    b = get(r['url'])
    x = pd.read_parquet(io.BytesIO(b)) if r['format'].lower() == 'parquet' else pd.read_csv(io.BytesIO(b), sep=';', decimal=',', encoding='latin1', low_memory=False)
    col = lambda *n: next(c for c in x.columns if any(k.lower() == c.lower() for k in n))
    ind, ano, val = col('SigIndicador'), col('AnoIndice'), col('VlrIndiceEnviado')
    conj, per = col('IdeConjUndConsumidoras'), col('NumPeriodoIndice')
    x[val] = pd.to_numeric(x[val], errors='coerce')
    cheio = x.groupby(ano)[per].nunique()
    a = int(cheio[cheio >= 12].index.max())  # último ano com os 12 meses
    def br(sigla, ano_):
        y = x[x[ano] == ano_]
        p = y[y[ind] == sigla].groupby(conj)[val].sum()          # soma dos meses = indicador anual do conjunto
        n = y[y[ind].isin(['NumConsumidorConj', 'Consumidores'])].groupby(conj)[val].mean()
        if n.empty: raise RuntimeError('base sem número de consumidores por conjunto')
        k = p.index.intersection(n.index)
        return float((p[k] * n[k]).sum() / n[k].sum())
    return {s: (br(s, a), br(s, a - 1), a) for s in ('DEC', 'FEC')}

@functools.lru_cache(None)
def _cont(): return continuidade()

def dec():
    v, b, a = _cont()['DEC']; g = (round(v * 60) / round(b * 60) - 1) * 100  # sobre os minutos mostrados
    hm = lambda h: (lambda m: f'{m // 60} h {m % 60:02d} min')(round(h * 60))
    return dict(id='dec', dir=-1 if v < b else 1, fonte='ANEEL', ref=str(a), valor=three(lambda l: hm(v)),
        rotulo=three(lambda l: {'pt': 'Horas sem luz por consumidor no ano (DEC)', 'en': 'Outage hours per customer (SAIDI)', 'es': 'Horas sin luz por consumidor en el año (DEC)'}[l]),
        delta=three(lambda l: {'pt': f'{sig(g,l)}% sobre {a-1} ({hm(b)})', 'en': f'{sig(g,l)}% vs. {a-1} ({hm(b)})', 'es': f'{sig(g,l)}% sobre {a-1} ({hm(b)})'}[l]),
        leitura=three(lambda l: {'pt': 'Rede mais resiliente aparece aqui primeiro.', 'en': 'A more resilient grid shows up here first.', 'es': 'Una red más resiliente aparece aquí primero.'}[l]),
        periodo=three(lambda l: str(a)))

def fec():
    v, b, a = _cont()['FEC']
    return dict(id='fec', dir=-1 if v < b else 1, fonte='ANEEL', ref=str(a), valor=three(lambda l: fmt(v, 2, l)),
        rotulo=three(lambda l: {'pt': 'Interrupções por consumidor no ano (FEC)', 'en': 'Interruptions per customer (SAIFI)', 'es': 'Interrupciones por consumidor en el año (FEC)'}[l]),
        delta=three(lambda l: {'pt': f'eram {fmt(b,2,l)} em {a-1}', 'en': f'{fmt(b,2,l)} in {a-1}', 'es': f'eran {fmt(b,2,l)} en {a-1}'}[l]),
        leitura=three(lambda l: {'pt': 'Quantas vezes a luz cai, em média, para cada consumidor.', 'en': 'How often power goes out, on average, per customer.', 'es': 'Cuántas veces se corta la luz, en promedio, por consumidor.'}[l]),
        periodo=three(lambda l: str(a)))

def corte():
    """Curtailment: o cartão já existe no painel principal. Aqui só aponta para ele (mesmo número)."""
    p = os.path.join(os.path.dirname(dest), 'painel.json')
    k = next(k for k in json.load(open(p))['kpis'] if k['id'] == 'corte')
    return {x: v for x, v in k.items() if x != 'link'}

# ---------------------------------------------------------------- Pendentes (entram quando a coleta estiver pronta)
def emissoes():    raise NotImplementedError('fator médio mensal do MCTI ainda sem coleta automática (página com captcha)')
def intensidade(): raise NotImplementedError('BEN (EPE) e PIB (IBGE): anual, coleta a escrever')
def clima():       raise NotImplementedError('base de interrupções da ANEEL por causa: pesada, coleta a escrever')
def iasc():        raise NotImplementedError('IASC (ANEEL): anual, coleta a escrever')

# Domicílios com energia e tarifa social: sem coleta automática por enquanto (ver LEIAME).
# Usam o valor conferido em transicao_base.json, atualizado à mão uma vez por ano / por trimestre.

dest = sys.argv[1] if len(sys.argv) > 1 else 'data/transicao.json'
for f in (renovaveis, mmgd_ger, tarifa_ipca, sobrecusto, dec, fec, corte):
    kpi(f)

# Textos de leitura dos cartões: o que o número quer dizer para quem lê. Método fica fora do cartão.
LEITURA = {
 "renovaveis": {
  "pt": "Quase toda a eletricidade do país já vem de fonte limpa. Em ano de pouca chuva as térmicas entram e a conta sobe com a bandeira tarifária.",
  "en": "Almost all of Brazil's electricity already comes from clean sources. In dry years thermal plants step in and bills rise with the tariff flag.",
  "es": "Casi toda la electricidad del país ya viene de fuente limpia. En año de poca lluvia entran las térmicas y la cuenta sube con la bandera tarifaria."
 },
 "mmgd_ger": {
  "pt": "Painéis solares em telhados, comércios e pequenas usinas: a parte da transição que o próprio consumidor faz, e que reduz a conta de quem instala.",
  "en": "Solar panels on rooftops, shops and small plants: the part of the transition consumers build themselves, cutting the bill of whoever installs them.",
  "es": "Paneles solares en techos, comercios y pequeñas plantas: la parte de la transición que hace el propio consumidor, y que reduce la cuenta de quien instala."
 },
 "domicilios": {
  "pt": "Quase todo lar tem luz. Quem ainda não tem vive em áreas isoladas do Norte, onde levar a rede é mais caro e mais lento.",
  "en": "Almost every home has power. Those still without it live in isolated areas of the North, where extending the grid costs more and takes longer.",
  "es": "Casi todo hogar tiene luz. Quien aún no la tiene vive en zonas aisladas del Norte, donde llevar la red es más caro y más lento."
 },
 "tarifa_social": {
  "pt": "Famílias de baixa renda inscritas no CadÚnico pagam a conta de luz com desconto. Quem tem direito e não recebe pode procurar a distribuidora.",
  "en": "Low-income families registered in CadÚnico pay a discounted power bill. Those entitled who do not get it can contact their utility.",
  "es": "Las familias de bajos ingresos inscritas en el CadÚnico pagan la luz con descuento. Quien tiene derecho y no lo recibe puede acudir a la distribuidora."
 },
 "tarifa_ipca": {
  "pt": "Negativo quer dizer que a conta de luz subiu menos que os outros preços do dia a dia.",
  "en": "Negative means the power bill rose less than other everyday prices.",
  "es": "Negativo quiere decir que la cuenta de luz subió menos que los demás precios del día a día."
 },
 "sobrecusto": {
  "pt": "Negativo quer dizer que a conta de luz pesa menos no orçamento de quem ganha o salário mínimo.",
  "en": "Negative means the power bill weighs less on the budget of minimum-wage earners.",
  "es": "Negativo quiere decir que la cuenta de luz pesa menos en el presupuesto de quien gana el salario mínimo."
 },
 "dec": {
  "pt": "Cada hora a menos no escuro é menos comida perdida na geladeira e menos comércio parado.",
  "en": "Every hour less in the dark means less food spoiled in the fridge and fewer businesses at a standstill.",
  "es": "Cada hora menos a oscuras es menos comida perdida en la heladera y menos comercio parado."
 },
 "fec": {
  "pt": "Quantas vezes por ano a luz cai, em média, em cada casa ou empresa. Para quem trabalha ligado na tomada, cada queda conta.",
  "en": "How many times a year the power goes out, on average, at each home or business. For anyone who works plugged in, every outage counts.",
  "es": "Cuántas veces al año se corta la luz, en promedio, en cada casa o empresa. Para quien trabaja enchufado, cada corte cuenta."
 },
 "corte": {
  "pt": "Vento e sol jogados fora porque a rede não deu conta de levar ou usar a energia. Mais corte deixa a próxima usina limpa mais cara de financiar.",
  "en": "Wind and sun thrown away because the grid could not carry or use the power. More curtailment makes the next clean plant costlier to finance.",
  "es": "Viento y sol desperdiciados porque la red no pudo llevar ni usar la energía. Más corte encarece financiar la próxima planta limpia."
 }
}

ORDEM = ['renovaveis', 'mmgd_ger', 'domicilios', 'tarifa_social', 'tarifa_ipca', 'sobrecusto', 'dec', 'fec', 'corte']
GRUPO = dict(renovaveis='descarb', mmgd_ger='descarb', domicilios='acesso', tarifa_social='acesso',
             tarifa_ipca='tarifas', sobrecusto='tarifas', dec='integracao', fec='integracao', corte='integracao')
base = {k['id']: k for k in json.load(open(os.path.join(AQUI, 'transicao_base.json')))['kpis']}
antigos = {}
if os.path.exists(dest):
    try: antigos = {k['id']: k for k in json.load(open(dest))['kpis']}
    except Exception: pass
novos = {k['id']: dict(k, origem='painel' if k['id'] == 'corte' else 'auto') for k in kpis}
final = []
for i in ORDEM:
    k = novos.get(i) or antigos.get(i) or base.get(i)
    if k: final.append(dict(k, grupo=GRUPO[i], leitura=LEITURA.get(i, k.get('leitura'))))
out = dict(gerado=dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%MZ'), kpis=final, erros=erros,
           mantidos=[i for i in ORDEM if i not in novos and (i in antigos or i in base)],
           pendentes=['emissoes', 'intensidade', 'clima_frequencia', 'clima_duracao', 'iasc'])
json.dump(out, open(dest, 'w'), ensure_ascii=False, indent=1)
print('atualizados:', list(novos), '| mantidos:', out['mantidos'], '| erros:', erros)
