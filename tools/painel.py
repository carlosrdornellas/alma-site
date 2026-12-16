#!/usr/bin/env python3
"""Gera data/painel.json com grandes números do setor elétrico (dados abertos ONS e ANEEL).
Roda todo mês pelo GitHub Actions (.github/workflows/painel.yml). Uso: python tools/painel.py [saida.json]"""
import io, json, os, subprocess, sys, time, datetime as dt, urllib.request
import pandas as pd

ONS = 'https://ons-aws-prod-opendata.s3.amazonaws.com/dataset'
ANEEL = 'https://dadosabertos.aneel.gov.br'
CCEE = 'https://dadosabertos.ccee.org.br/api/3/action/'
UA = {'User-Agent': 'alma-site-painel/1.0 (+https://almaenergia.com.br)'}
MES = {'pt': 'jan fev mar abr mai jun jul ago set out nov dez'.split(),
       'en': 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split(),
       'es': 'ene feb mar abr may jun jul ago sep oct nov dic'.split()}

def get(url, tries=4):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=300) as r:
                return r.read()
        except Exception as e:
            if i == tries - 1:
                # alternativa: curl (outra pilha TLS)
                r = subprocess.run(['curl', '-sfL', '--retry', '3', '-m', '600', '-A', UA['User-Agent'], url], capture_output=True)
                if r.returncode == 0: return r.stdout
                raise
            time.sleep(5 * (i + 1))

def aneel_url(resource_id):
    r = json.loads(get(f'{ANEEL}/api/3/action/resource_show?id={resource_id}'))['result']
    return r['url']

def csv(b, **kw): return pd.read_csv(io.BytesIO(b), sep=';', **kw)
def fmt(x, nd=1, lang='pt'):
    s = f'{x:,.{nd}f}'
    return s if lang == 'en' else s.replace(',', '§').replace('.', ',').replace('§', '.')
def mlabel(d, lang): return f'{MES[lang][d.month-1]}. {d.year}' if lang != 'en' else f'{MES[lang][d.month-1]} {d.year}'
def pct(a, b): return (a / b - 1) * 100
def sig(x, lang='pt'): return ('+' if x >= 0 else '−') + fmt(abs(x), 1, lang)

def three(fn): return {l: fn(l) for l in ('pt', 'en', 'es')}

hoje = dt.date.today()
kpis, erros = [], []

def kpi(fn):
    try: kpis.append(fn())
    except Exception as e: erros.append(f'{fn.__name__}: {e!r}')

# 1. Carga do SIN (ONS), 12 meses
def carga():
    c = csv(get(f'{ONS}/carga_energia_me/CARGA_MENSAL.csv'))
    c['din_instante'] = pd.to_datetime(c.din_instante)
    m = c.groupby('din_instante').val_cargaenergiamwmed.sum()
    m = m[m > 1000]
    ult = m.index.max(); a = m.iloc[-12:].mean(); b = m.iloc[-24:-12].mean()
    g = pct(a, b)
    serie = [[str(d.date()), round(float(x) / 1000, 2)] for d, x in m.iloc[-12:].items()]
    return dict(id='carga', dir=1 if g>0 else -1, serie=serie, un='GWmed', nd=1, tipo='linha', fonte='ONS', ref=str(ult.date()), valor=three(lambda l: fmt(a/1000, 1, l) + (' GWmed' if l != 'en' else ' GW avg')),
        rotulo=three(lambda l: {'pt': 'Carga do SIN, média de 12 meses', 'en': 'Grid load (SIN), 12-month average', 'es': 'Carga del SIN, promedio de 12 meses'}[l]),
        delta=three(lambda l: {'pt': f'{sig(g,l)}% sobre os 12 meses anteriores', 'en': f'{sig(g,l)}% vs. prior 12 months', 'es': f'{sig(g,l)}% sobre los 12 meses anteriores'}[l]),
        leitura=three(lambda l: {'pt': 'Ritmo da demanda: orienta contratação de longo prazo e risco de sobra ou falta de energia.',
                                 'en': 'Demand pace: drives long-term contracting and the risk of surplus or shortage.',
                                 'es': 'Ritmo de la demanda: orienta la contratación de largo plazo y el riesgo de sobra o falta de energía.'}[l]),
        periodo=three(lambda l: 'até ' + mlabel(ult, l) if l == 'pt' else ('through ' + mlabel(ult, l) if l == 'en' else 'hasta ' + mlabel(ult, l))))

# 2. Curtailment eólico + solar (ONS), 12 meses
def corte():
    meses = []
    d = hoje.replace(day=1)
    while len(meses) < 12:
        d = (d - dt.timedelta(days=1)).replace(day=1)
        meses.append(d)
    ger = cut = 0.0; ult = None; pm = {}
    for fonte in ('EOLICA', 'FOTOVOLTAICA'):
        for m in meses:
            u = f'{ONS}/restricao_coff_{fonte.lower()}_tm/RESTRICAO_COFF_{fonte}_{m.year}_{m.month:02d}.parquet'
            try: x = pd.read_parquet(io.BytesIO(get(u, 2)), columns=['val_geracao', 'val_geracaoreferencia', 'cod_razaorestricao'])
            except Exception: continue
            ult = max(ult or m, m)
            g = x.val_geracao.sum() / 2
            r = x[x.cod_razaorestricao.notna()]
            k = (r.val_geracaoreferencia - r.val_geracao).clip(lower=0).sum() / 2
            ger += g; cut += k
            a, b = pm.get(m, (0.0, 0.0)); pm[m] = (a + g, b + k)
    p = cut / (ger + cut) * 100
    twh = cut / 1e6
    serie = [[str(m), round(b / (a + b) * 100, 2)] for m, (a, b) in sorted(pm.items())]
    return dict(id='corte', serie=serie, un='%', nd=1, tipo='barra', fonte='ONS', ref=str(ult), valor=three(lambda l: fmt(p, 1, l) + '%'),
        rotulo=three(lambda l: {'pt': 'Geração eólica e solar cortada pelo ONS', 'en': 'Wind and solar output curtailed by ONS', 'es': 'Generación eólica y solar recortada por el ONS'}[l]),
        delta=three(lambda l: {'pt': f'{fmt(twh,1,l)} TWh em 12 meses', 'en': f'{fmt(twh,1,l)} TWh in 12 months', 'es': f'{fmt(twh,1,l)} TWh en 12 meses'}[l]),
        leitura=three(lambda l: {'pt': 'Receita que geradores deixam de faturar: pesa em PPAs, financiamento e escolha de local.',
                                 'en': 'Revenue generators lose: it weighs on PPAs, financing and site selection.',
                                 'es': 'Ingreso que los generadores dejan de facturar: pesa en PPAs, financiamiento y elección de sitio.'}[l]),
        periodo=three(lambda l: {'pt': 'até ', 'en': 'through ', 'es': 'hasta '}[l] + mlabel(ult, l)))

# 3. Reservatórios (ONS), hoje x um ano antes
def ear():
    def sin(ano):
        e = csv(get(f'{ONS}/ear_subsistema_di/EAR_DIARIO_SUBSISTEMA_{ano}.csv'))
        e['ear_data'] = pd.to_datetime(e.ear_data)
        return e.groupby('ear_data').apply(lambda g: g.ear_verif_subsistema_mwmes.sum() / g.ear_max_subsistema.sum() * 100, include_groups=False)
    s = sin(hoje.year)
    ult = s.index.max(); v = s[ult]
    p = sin(ult.year - 1); ant = p[p.index <= ult - pd.DateOffset(years=1)].iloc[-1]
    dpp = v - ant
    t = pd.concat([p, s]).sort_index()
    me = t.groupby(t.index.to_period('M')).last().iloc[-13:]
    serie = [[str(k.to_timestamp().date()), round(float(x), 2)] for k, x in me.items()]
    return dict(id='ear', dir=1 if dpp>0 else -1, serie=serie, un='%', nd=1, tipo='linha', fonte='ONS', ref=str(ult.date()), valor=three(lambda l: fmt(v, 1, l) + '%'),
        rotulo=three(lambda l: {'pt': 'Nível dos reservatórios do SIN', 'en': 'SIN hydro reservoir storage', 'es': 'Nivel de los embalses del SIN'}[l]),
        delta=three(lambda l: {'pt': f'{sig(dpp,l)} p.p. sobre um ano antes', 'en': f'{sig(dpp,l)} pp vs. a year earlier', 'es': f'{sig(dpp,l)} p.p. sobre un año antes'}[l]),
        leitura=three(lambda l: {'pt': 'Água guardada é o principal motor do preço de curto prazo e das bandeiras.',
                                 'en': 'Stored water is the main driver of spot prices and tariff flags.',
                                 'es': 'El agua almacenada es el principal motor del precio de corto plazo y de las banderas.'}[l]),
        periodo=three(lambda l: ult.strftime('%d/%m/%Y') if l != 'en' else ult.strftime('%b %d, %Y')))

# 4. CMO Sudeste (ONS), média de 30 dias
def cmo():
    c = csv(get(f'{ONS}/cmo_tm/CMO_SEMIHORARIO_{hoje.year}.csv'))
    c['din_instante'] = pd.to_datetime(c.din_instante)
    c = c[c.id_subsistema.str.strip() == 'SE']
    ult = c.din_instante.max()
    v = c[c.din_instante > ult - pd.Timedelta(days=30)].val_cmo.mean()
    return dict(id='cmo', fonte='ONS', ref=str(ult.date()), valor=three(lambda l: 'R$ ' + fmt(v, 0, l) + '/MWh'),
        rotulo=three(lambda l: {'pt': 'Custo marginal de operação, Sudeste', 'en': 'Marginal operating cost, Southeast', 'es': 'Costo marginal de operación, Sudeste'}[l]),
        delta=three(lambda l: {'pt': 'média dos últimos 30 dias', 'en': 'last 30-day average', 'es': 'promedio de los últimos 30 días'}[l]),
        leitura=three(lambda l: {'pt': 'Base do preço de curto prazo (PLD): sinaliza o custo de ficar exposto ao mercado spot.',
                                 'en': 'Basis of the spot price (PLD): signals the cost of spot-market exposure.',
                                 'es': 'Base del precio de corto plazo (PLD): señala el costo de quedar expuesto al spot.'}[l]),
        periodo=three(lambda l: {'pt': 'até ', 'en': 'through ', 'es': 'hasta '}[l] + (ult.strftime('%d/%m/%Y') if l != 'en' else ult.strftime('%b %d, %Y'))))

# 5. Micro e minigeração distribuída (ANEEL)
def mmgd():
    g = pd.read_parquet(io.BytesIO(get(aneel_url('cd29f6eb-e08d-4db7-b6fb-ed6e3b682d27'))), columns=['MdaPotenciaInstaladaKW', 'DthAtualizaCadastralEmpreend', 'DatGeracaoConjuntoDados'])
    tot = g.MdaPotenciaInstaladaKW.sum() / 1e6
    d = pd.to_datetime(g.DthAtualizaCadastralEmpreend, errors='coerce')
    ref = pd.to_datetime(g.DatGeracaoConjuntoDados.iloc[0])
    novo = g[d > ref - pd.DateOffset(years=1)].MdaPotenciaInstaladaKW.sum() / 1e6
    idx = pd.period_range(end=ref.to_period('M'), periods=12, freq='M')
    serie = [[str(k.to_timestamp().date()), round(float(g[d <= k.to_timestamp(how='end')].MdaPotenciaInstaladaKW.sum() / 1e6), 2)] for k in idx]
    return dict(id='mmgd', dir=1, serie=serie, un='GW', nd=1, tipo='linha', fonte='ANEEL', ref=str(ref.date()), valor=three(lambda l: fmt(tot, 1, l) + ' GW'),
        rotulo=three(lambda l: {'pt': 'Micro e minigeração distribuída instalada', 'en': 'Installed distributed generation (DG)', 'es': 'Micro y minigeneración distribuida instalada'}[l]),
        delta=three(lambda l: {'pt': f'{fmt(novo,1,l)} GW conectados em 12 meses', 'en': f'{fmt(novo,1,l)} GW connected in 12 months', 'es': f'{fmt(novo,1,l)} GW conectados en 12 meses'}[l]),
        leitura=three(lambda l: {'pt': 'Muda a curva de carga das distribuidoras e a divisão de custos entre consumidores.',
                                 'en': 'It reshapes utility load curves and how costs are shared among consumers.',
                                 'es': 'Cambia la curva de carga de las distribuidoras y el reparto de costos entre consumidores.'}[l]),
        periodo=three(lambda l: ref.strftime('%d/%m/%Y') if l != 'en' else ref.strftime('%b %d, %Y')))

# 6. Expansão da oferta centralizada (ANEEL SIGA), 12 meses
def expansao():
    s = csv(get(aneel_url('11ec447d-698d-4ab8-977f-b424d5deee6a')), decimal=',', low_memory=False)
    s = s[s.DscFaseUsina == 'Operação']
    s['d'] = pd.to_datetime(s.DatEntradaOperacao, errors='coerce')
    ref = pd.to_datetime(s.DatGeracaoConjuntoDados.iloc[0])
    tot = s.MdaPotenciaFiscalizadaKw.sum() / 1e6
    n = s[s.d > ref - pd.DateOffset(years=1)]
    add = n.MdaPotenciaFiscalizadaKw.sum() / 1e6
    mon = n.groupby(n.d.dt.to_period('M')).MdaPotenciaFiscalizadaKw.sum() / 1e6
    idx = pd.period_range(end=(ref - pd.DateOffset(months=1)).to_period('M'), periods=12, freq='M')
    serie = [[str(k.to_timestamp().date()), round(float(mon.get(k, 0)), 3)] for k in idx]
    ren = n[n.SigTipoGeracao.isin(['EOL', 'UFV'])].MdaPotenciaFiscalizadaKw.sum() / 1e6 / add * 100 if add else 0
    return dict(id='expansao', dir=1, serie=serie, un='GW', nd=2, tipo='barra', fonte='ANEEL', ref=str(ref.date()), valor=three(lambda l: fmt(tot, 1, l) + ' GW'),
        rotulo=three(lambda l: {'pt': 'Capacidade centralizada em operação', 'en': 'Utility-scale capacity in operation', 'es': 'Capacidad centralizada en operación'}[l]),
        delta=three(lambda l: {'pt': f'+{fmt(add,1,l)} GW em 12 meses, {fmt(ren,0,l)}% eólica e solar', 'en': f'+{fmt(add,1,l)} GW in 12 months, {fmt(ren,0,l)}% wind and solar', 'es': f'+{fmt(add,1,l)} GW en 12 meses, {fmt(ren,0,l)}% eólica y solar'}[l]),
        leitura=three(lambda l: {'pt': 'Oferta crescendo mais que a carga pressiona preços e amplia cortes de geração.',
                                 'en': 'Supply outpacing load pushes prices down and widens curtailment.',
                                 'es': 'Oferta que crece más que la carga presiona precios y amplía los recortes.'}[l]),
        periodo=three(lambda l: ref.strftime('%d/%m/%Y') if l != 'en' else ref.strftime('%b %d, %Y')))

# 7. CDE (ANEEL), orçamento de despesas do ano
def cde():
    c = csv(get(aneel_url('90430056-d594-4f42-8b89-6c15839e5377')), decimal=',')
    x = c[c.DscTipoFonte == 'Despesa'].groupby('AnoReferencia').VlrCusteio.sum() / 1e9
    ano = int(x.index.max()); v = x[ano]; g = pct(v, x[ano - 1])
    serie = [[str(int(k)), round(float(y), 2)] for k, y in x.iloc[-8:].items()]
    return dict(id='cde', dir=1 if g>0 else -1, serie=serie, un='R$ bi', nd=1, tipo='barra', fonte='ANEEL', ref=str(ano), valor=three(lambda l: ('R$ ' if l != 'en' else 'R$ ') + fmt(v, 1, l) + (' bi' if l == 'pt' else (' bn' if l == 'en' else ' mil M'))),
        rotulo=three(lambda l: {'pt': f'Orçamento da CDE em {ano}', 'en': f'CDE subsidy budget, {ano}', 'es': f'Presupuesto de la CDE en {ano}'}[l]),
        delta=three(lambda l: {'pt': f'{sig(g,l)}% sobre {ano-1}', 'en': f'{sig(g,l)}% vs. {ano-1}', 'es': f'{sig(g,l)}% sobre {ano-1}'}[l]),
        leitura=three(lambda l: {'pt': 'Encargo de subsídios pago por todos na conta de luz.',
                                 'en': 'Subsidy charge paid by every consumer on the power bill.',
                                 'es': 'Cargo de subsidios que todos pagan en la factura de luz.'}[l]),
        periodo=three(lambda l: str(ano)))

# 8. Bandeira tarifária (ANEEL)
def bandeira():
    b = csv(get(aneel_url('0591b8f6-fe54-437b-b72b-1aa2efd46e42')), decimal=',')
    b['DatCompetencia'] = pd.to_datetime(b.DatCompetencia)
    b = b.sort_values('DatCompetencia')
    u = b.iloc[-1]; ult = u.DatCompetencia
    ano = b[b.DatCompetencia > ult - pd.DateOffset(months=12)]
    nv = (ano.NomBandeiraAcionada != 'Verde').sum()
    nome = u.NomBandeiraAcionada
    tr = {'Verde': ('Verde', 'Green', 'Verde'), 'Amarela': ('Amarela', 'Yellow', 'Amarilla'), 'Vermelha P1': ('Vermelha 1', 'Red 1', 'Roja 1'), 'Vermelha P2': ('Vermelha 2', 'Red 2', 'Roja 2'), 'Escassez Hídrica': ('Escassez hídrica', 'Water scarcity', 'Escasez hídrica')}
    t = tr.get(nome, (nome, nome, nome))
    serie = [[str(r.DatCompetencia.date()), float(r.VlrAdicionalBandeira)] for r in ano.itertuples()]
    return dict(id='bandeira', serie=serie, un='R$/MWh', nd=2, tipo='barra', fonte='ANEEL', ref=str(ult.date()), valor=three(lambda l: t[('pt', 'en', 'es').index(l)]),
        rotulo=three(lambda l: {'pt': 'Bandeira tarifária do mês', 'en': 'Tariff flag this month', 'es': 'Bandera tarifaria del mes'}[l]),
        delta=three(lambda l: {'pt': f'{nv} de 12 meses com bandeira acionada', 'en': f'{nv} of the last 12 months with a surcharge flag', 'es': f'{nv} de 12 meses con bandera activada'}[l]),
        leitura=three(lambda l: {'pt': 'Sinal mensal do custo de gerar energia, repassado direto à conta do mercado cativo.',
                                 'en': 'Monthly signal of generation cost, passed straight to regulated consumers’ bills.',
                                 'es': 'Señal mensual del costo de generar, trasladada directo a la factura del mercado cautivo.'}[l]),
        periodo=three(lambda l: mlabel(ult, l)))


def ccee_rows(pkg, ano):
    res = json.loads(get(CCEE + 'package_show?id=' + pkg))['result']['resources']
    r = [x for x in res if x['name'].endswith(str(ano)) and x.get('datastore_active')]
    if not r: return []
    d = json.loads(get(f"{CCEE}datastore_search?resource_id={r[-1]['id']}&limit=32000"))['result']
    return d['records']

# PLD médio mensal, Sudeste (CCEE)
def pld():
    rows = ccee_rows('pld_media_mensal', hoje.year - 1) + ccee_rows('pld_media_mensal', hoje.year)
    m = pd.DataFrame(rows)
    m = m[m.SUBMERCADO.str.upper().str.strip() == 'SUDESTE']
    m['mes'] = pd.to_datetime(m.MES_REFERENCIA.astype(str), format='%Y%m')
    m = m.sort_values('mes').drop_duplicates('mes', keep='last')
    u = m.iloc[-1]; ult = u.mes; v = float(u.PLD_MEDIA_MES)
    a12 = m.iloc[-12:].PLD_MEDIA_MES.astype(float)
    t = pd.DataFrame(rows); t['mes'] = pd.to_datetime(t.MES_REFERENCIA.astype(str), format='%Y%m')
    t = t[t.mes == ult]; sub = {r.SUBMERCADO.upper().strip(): float(r.PLD_MEDIA_MES) for r in t.itertuples()}
    SG = {'SUL': 'S', 'NORDESTE': 'NE', 'NORTE': 'N'}
    serie = [[str(d.date()), round(float(x), 2)] for d, x in zip(m.mes.iloc[-12:], a12)]
    return dict(id='pld', serie=serie, un='R$/MWh', nd=0, tipo='linha', fonte='CCEE', ref=str(ult.date()), valor=three(lambda l: 'R$ ' + fmt(v, 0, l) + '/MWh'),
        rotulo=three(lambda l: {'pt': 'PLD médio no mês, Sudeste e demais submercados', 'en': 'Average spot price (PLD), Southeast and other submarkets', 'es': 'PLD promedio en el mes, Sudeste y demás submercados'}[l]),
        delta=three(lambda l: ' · '.join(f"{SG[k]} R$ {fmt(sub[k],0,l)}" for k in ('SUL', 'NORDESTE', 'NORTE') if k in sub) + {'pt': f'; 12 meses: R$ {fmt(a12.min(),0,l)} a {fmt(a12.max(),0,l)}', 'en': f'; 12 months: R$ {fmt(a12.min(),0,l)} to {fmt(a12.max(),0,l)}', 'es': f'; 12 meses: R$ {fmt(a12.min(),0,l)} a {fmt(a12.max(),0,l)}'}[l]),
        leitura=three(lambda l: {'pt': 'Preço da energia não contratada: mede o risco de quem fica exposto ou vende sobras.',
                                 'en': 'Price of uncontracted energy: measures the risk of being exposed or selling surplus.',
                                 'es': 'Precio de la energía no contratada: mide el riesgo de quedar expuesto o vender sobras.'}[l]),
        periodo=three(lambda l: mlabel(ult, l)))

# Participação do mercado livre no consumo (CCEE)
def livre():
    rows = []
    for a in (hoje.year - 2, hoje.year - 1, hoje.year): rows += ccee_rows('consumo_mensal_ambiente_comercializacao', a)
    m = pd.DataFrame(rows)
    m['mes'] = pd.to_datetime(m.MES_REFERENCIA.astype(str), format='%Y%m')
    m = m.sort_values('mes').drop_duplicates('mes', keep='last')
    acl, acr = m.CONSUMO_TOTAL_ACL.astype(float), m.CONSUMO_TOTAL_ACR.astype(float)
    sh = lambda i, j: acl.iloc[i:j].sum() / (acl.iloc[i:j].sum() + acr.iloc[i:j].sum()) * 100
    v = sh(-12, None); b = sh(-24, -12) if len(m) >= 24 else None
    ult = m.mes.iloc[-1]
    mm = (acl / (acl + acr) * 100)
    serie = [[str(d.date()), round(float(x), 2)] for d, x in zip(m.mes.iloc[-12:], mm.iloc[-12:])]
    dl = (lambda l: {'pt': f'{sig(v-b,l)} p.p. sobre os 12 meses anteriores', 'en': f'{sig(v-b,l)} pp vs. prior 12 months', 'es': f'{sig(v-b,l)} p.p. sobre los 12 meses anteriores'}[l]) if b is not None else (lambda l: '')
    return dict(id='livre', dir=(1 if v-b>0 else -1) if b is not None else 0, serie=serie, un='%', nd=1, tipo='linha', fonte='CCEE', ref=str(ult.date()), valor=three(lambda l: fmt(v, 1, l) + '%'),
        rotulo=three(lambda l: {'pt': 'Consumo atendido no mercado livre', 'en': 'Consumption served by the free market', 'es': 'Consumo atendido en el mercado libre'}[l]),
        delta=three(dl),
        leitura=three(lambda l: {'pt': 'Com a abertura do mercado, mais consumidores escolhem fornecedor e negociam preço e prazo.',
                                 'en': 'As the market opens, more consumers choose their supplier and negotiate price and term.',
                                 'es': 'Con la apertura del mercado, más consumidores eligen proveedor y negocian precio y plazo.'}[l]),
        periodo=three(lambda l: {'pt': '12 meses até ', 'en': '12 months through ', 'es': '12 meses hasta '}[l] + mlabel(ult, l)))

# Transmissão: rede em operação (ONS)
def rede():
    lt = csv(get(f'{ONS}/linha_transmissao/LINHA_TRANSMISSAO.csv'))
    lt['d'] = pd.to_datetime(lt.dat_entradaoperacao, errors='coerce'); lt['x'] = pd.to_datetime(lt.dat_desativacao, errors='coerce')
    op = lt[lt.d.notna() & lt.x.isna() & (lt.d <= pd.Timestamp(hoje))]
    ref = op.d.max()
    km = op.val_comprimento.sum() / 1000
    novo = op[op.d > pd.Timestamp(hoje) - pd.DateOffset(years=1)]
    nk = novo.val_comprimento.sum()
    idx = pd.period_range(end=pd.Timestamp(hoje).to_period('M'), periods=12, freq='M')
    mon = novo.groupby(novo.d.dt.to_period('M')).val_comprimento.sum()
    serie = [[str(k.to_timestamp().date()), round(float(mon.get(k, 0)), 1)] for k in idx]
    return dict(id='rede', dir=1, serie=serie, un='km', nd=0, tipo='barra', fonte='ONS', ref=str(ref.date()),
        valor=three(lambda l: fmt(km, 1, l) + (' mil km' if l != 'en' else 'k km')),
        rotulo=three(lambda l: {'pt': 'Linhas de transmissão em operação', 'en': 'Transmission lines in operation', 'es': 'Líneas de transmisión en operación'}[l]),
        delta=three(lambda l: {'pt': f'+{fmt(nk,0,l)} km em 12 meses', 'en': f'+{fmt(nk,0,l)} km in 12 months', 'es': f'+{fmt(nk,0,l)} km en 12 meses'}[l]),
        leitura=three(lambda l: {'pt': 'Rede que chega antes do gargalo reduz cortes e libera conexão de novos projetos.',
                                 'en': 'Grid that arrives ahead of bottlenecks cuts curtailment and frees up connections.',
                                 'es': 'Red que llega antes del cuello de botella reduce recortes y libera conexión.'}[l]),
        periodo=three(lambda l: {'pt': 'até ', 'en': 'through ', 'es': 'hasta '}[l] + (ref.strftime('%d/%m/%Y') if l != 'en' else ref.strftime('%b %d, %Y'))))

# Transmissão: leilões (ANEEL)
def leilao():
    L = csv(get(aneel_url('453cb742-8089-4c16-aaf2-42088b5553dc')), decimal=',', encoding='latin1')
    L['DatLeilao'] = pd.to_datetime(L.DatLeilao)
    u = L.DatLeilao.max(); x = L[L.DatLeilao == u]
    inv = x.VlrInvestimentoPrevisto.sum() / 1e9
    des = (1 - x.VlrRAPVencedorLeilao.sum() / x.VlrRAPEditalLeilao.sum()) * 100
    km = x.MdaExtensaoLinhaTransmissaoKm.sum()
    a = L.groupby(L.DatLeilao.dt.year).VlrInvestimentoPrevisto.sum() / 1e9
    serie = [[str(int(k)), round(float(v), 2)] for k, v in a.iloc[-8:].items()]
    return dict(id='leilao', serie=serie, un='R$ bi', nd=1, tipo='barra', fonte='ANEEL', ref=str(u.date()),
        valor=three(lambda l: 'R$ ' + fmt(inv, 1, l) + (' bi' if l == 'pt' else (' bn' if l == 'en' else ' mil M'))),
        rotulo=three(lambda l: {'pt': 'Investimento no último leilão de transmissão', 'en': 'Investment in the latest transmission auction', 'es': 'Inversión en la última subasta de transmisión'}[l]),
        delta=three(lambda l: {'pt': f'{fmt(km,0,l)} km, deságio de {fmt(des,0,l)}% na receita', 'en': f'{fmt(km,0,l)} km, {fmt(des,0,l)}% revenue discount', 'es': f'{fmt(km,0,l)} km, descuento de {fmt(des,0,l)}% en el ingreso'}[l]),
        leitura=three(lambda l: {'pt': 'Deságio alto barateia a tarifa, mas exige atenção a prazo e execução das obras.',
                                 'en': 'Deep discounts lower tariffs but call for close watch on delivery.',
                                 'es': 'Un descuento alto abarata la tarifa, pero exige atención a plazos y obras.'}[l]),
        periodo=three(lambda l: mlabel(u, l)))

# Distribuição: tarifa residencial média (ANEEL)
def tarifa():
    t = pd.read_parquet(io.BytesIO(get(aneel_url('9af99ef4-376a-4493-a075-5e48ab4da51b'))))
    t['ini'] = pd.to_datetime(t.DatInicioVigencia, errors='coerce'); t['fim'] = pd.to_datetime(t.DatFimVigencia, errors='coerce')
    r = t[(t.DscBaseTarifaria == 'Tarifa de Aplicação') & (t.DscSubGrupo == 'B1') & (t.DscModalidadeTarifaria == 'Convencional') & (t.DscSubClasse == 'Residencial') & (t.DscDetalhe == 'Não se aplica')]
    def at(day):
        x = r[(r.ini <= day) & (r.fim >= day)].groupby('SigAgente')[['VlrTUSD', 'VlrTE']].first()
        return float((x.VlrTUSD + x.VlrTE).mean()), len(x)
    h = pd.Timestamp(hoje); v, n = at(h); a, _ = at(h - pd.DateOffset(years=1)); g = pct(v, a)
    idx = pd.period_range(end=h.to_period('M'), periods=12, freq='M')
    serie = [[str(k.to_timestamp().date()), round(at(min(k.to_timestamp(how='end'), h))[0], 1)] for k in idx]
    return dict(id='tarifa', dir=1 if g > 0 else -1, serie=serie, un='R$/MWh', nd=0, tipo='linha', fonte='ANEEL', ref=str(hoje),
        valor=three(lambda l: 'R$ ' + fmt(v, 0, l) + '/MWh'),
        rotulo=three(lambda l: {'pt': 'Tarifa residencial média, sem impostos', 'en': 'Average residential tariff, pre-tax', 'es': 'Tarifa residencial media, sin impuestos'}[l]),
        delta=three(lambda l: {'pt': f'{sig(g,l)}% em 12 meses, média de {n} distribuidoras', 'en': f'{sig(g,l)}% in 12 months, average of {n} utilities', 'es': f'{sig(g,l)}% en 12 meses, promedio de {n} distribuidoras'}[l]),
        leitura=three(lambda l: {'pt': 'Referência do custo cativo: base para comparar com o mercado livre e a geração própria.',
                                 'en': 'Benchmark of regulated cost, to compare with the free market and self-generation.',
                                 'es': 'Referencia del costo cautivo, para comparar con el mercado libre y la generación propia.'}[l]),
        periodo=three(lambda l: hoje.strftime('%d/%m/%Y') if l != 'en' else hoje.strftime('%b %d, %Y')))

# Comercialização: consumidores no mercado livre (CCEE)
def agentes():
    rows = []
    for a in (hoje.year - 1, hoje.year): rows += ccee_rows('agente_qtd_contabilizacao', a)
    m = pd.DataFrame(rows)
    m['mes'] = pd.to_datetime(m.MES_REFERENCIA.astype(str), format='%Y%m')
    m = m[m.CLASSE.str.contains('Consumidor', case=False)]
    q = m.groupby('mes').QUANTIDADE_AGENTE_CONTABILIZACAO.sum().sort_index()
    ult = q.index[-1]; v = int(q.iloc[-1]); b = int(q.iloc[-13]) if len(q) >= 13 else int(q.iloc[0])
    serie = [[str(k.date()), int(x)] for k, x in q.iloc[-12:].items()]
    return dict(id='agentes', dir=1 if v > b else -1, serie=serie, un='', nd=0, tipo='linha', fonte='CCEE', ref=str(ult.date()),
        valor=three(lambda l: fmt(v, 0, l)),
        rotulo=three(lambda l: {'pt': 'Consumidores livres e especiais na CCEE', 'en': 'Free-market consumers at CCEE', 'es': 'Consumidores libres y especiales en la CCEE'}[l]),
        delta=three(lambda l: {'pt': f'{sig(v-b,l)[0]}{fmt(abs(v-b),0,l)} em 12 meses', 'en': f'{sig(v-b,l)[0]}{fmt(abs(v-b),0,l)} in 12 months', 'es': f'{sig(v-b,l)[0]}{fmt(abs(v-b),0,l)} en 12 meses'}[l]),
        leitura=three(lambda l: {'pt': 'Quem negocia direto na CCEE; abaixo de 500 kW a migração passa a ser pelo comercializador varejista.',
                                 'en': 'Those trading directly at CCEE; below 500 kW, migration now runs through retail suppliers.',
                                 'es': 'Quien negocia directo en la CCEE; por debajo de 500 kW la migración pasa por el comercializador minorista.'}[l]),
        periodo=three(lambda l: mlabel(ult, l)))

def ccee_mensal(pkg, anos=2):
    rows = []
    for a in range(hoje.year - anos + 1, hoje.year + 1):
        try: rows += ccee_rows(pkg, a)
        except Exception: pass
    m = pd.DataFrame(rows)
    m['mes'] = pd.to_datetime(m.MES_REFERENCIA.astype(str).str[:6], format='%Y%m')
    return m

def mi(v, l):  # valor em R$ com escala
    if abs(v) >= 1e9: return 'R$ ' + fmt(v / 1e9, 2, l) + (' bi' if l == 'pt' else (' bn' if l == 'en' else ' mil M'))
    return 'R$ ' + fmt(v / 1e6, 0, l) + (' mi' if l == 'pt' else (' M' if l == 'en' else ' M'))

# Liquidação do mercado de curto prazo e inadimplência (CCEE)
def liquidacao():
    m = ccee_mensal('sumario_mensal_liquidacao').sort_values('mes').drop_duplicates('mes', keep='last')
    pre, inad = m.VALOR_TOTAL_LIQ_PRE.astype(float), m.VALOR_INAD.astype(float)
    tx = inad / pre * 100
    u = m.iloc[-1]; ult = u.mes; v = float(u.VALOR_TOTAL_LIQ_PRE); t = float(tx.iloc[-1])
    serie = [[str(d.date()), round(float(x), 2)] for d, x in zip(m.mes.iloc[-12:], tx.iloc[-12:])]
    return dict(id='liquidacao', serie=serie, un='%', nd=1, tipo='barra', fonte='CCEE', ref=str(ult.date()),
        valor=three(lambda l: mi(v, l)),
        rotulo=three(lambda l: {'pt': 'Liquidação do mercado de curto prazo no mês', 'en': 'Spot market settlement in the month', 'es': 'Liquidación del mercado de corto plazo en el mes'}[l]),
        delta=three(lambda l: {'pt': f'inadimplência de {fmt(t,1,l)}% (gráfico: % em 12 meses)', 'en': f'{fmt(t,1,l)}% unpaid (chart: % over 12 months)', 'es': f'impago de {fmt(t,1,l)}% (gráfico: % en 12 meses)'}[l]),
        leitura=three(lambda l: {'pt': 'Valor que não é pago trava o recebimento de quem tem crédito na CCEE e pesa no caixa.',
                                 'en': 'Unpaid amounts hold back payment to creditors at CCEE and strain cash flow.',
                                 'es': 'Lo que no se paga retrasa el cobro de quien tiene crédito en la CCEE y pesa en la caja.'}[l]),
        periodo=three(lambda l: mlabel(ult, l)))

# Encargos de serviços do sistema (ESS) (CCEE)
def ess():
    m = ccee_mensal('encargo_ess_ancilar')
    cols = [c for c in m.columns if c.startswith('ENCARGO_')]
    m['tot'] = m[cols].apply(pd.to_numeric, errors='coerce').fillna(0).sum(axis=1)
    q = m.groupby('mes').tot.sum().sort_index()
    ult = q.index[-1]; v12 = q.iloc[-12:].sum(); a12 = q.iloc[-24:-12].sum() if len(q) >= 24 else None
    serie = [[str(d.date()), round(float(x) / 1e6, 1)] for d, x in q.iloc[-12:].items()]
    g = pct(v12, a12) if a12 else None
    return dict(id='ess', dir=(1 if g and g > 0 else -1) if g is not None else 0, serie=serie, un='R$ mi', nd=0, tipo='barra', fonte='CCEE', ref=str(ult.date()),
        valor=three(lambda l: mi(v12, l)),
        rotulo=three(lambda l: {'pt': 'Encargos de serviços do sistema (ESS), 12 meses', 'en': 'System service charges (ESS), 12 months', 'es': 'Cargos por servicios del sistema (ESS), 12 meses'}[l]),
        delta=three(lambda l: ({'pt': f'{sig(g,l)}% sobre os 12 meses anteriores', 'en': f'{sig(g,l)}% vs. prior 12 months', 'es': f'{sig(g,l)}% sobre los 12 meses anteriores'}[l]) if g is not None else {'pt': 'despacho fora da ordem de mérito', 'en': 'out-of-merit dispatch', 'es': 'despacho fuera del orden de mérito'}[l]),
        leitura=three(lambda l: {'pt': 'Custo de despachar térmicas e serviços fora do preço, rateado entre todos os consumidores.',
                                 'en': 'Cost of out-of-merit thermal dispatch and services, shared by all consumers.',
                                 'es': 'Costo de despachar térmicas y servicios fuera del precio, repartido entre todos.'}[l]),
        periodo=three(lambda l: {'pt': '12 meses até ', 'en': '12 months through ', 'es': '12 meses hasta '}[l] + mlabel(ult, l)))

# Encargo de energia de reserva (CCEE)
def reserva():
    m = ccee_mensal('reserva_encargo').sort_values('mes').drop_duplicates('mes', keep='last')
    q = m.set_index('mes').ENCARGO_ENERGIA_RESERVA.astype(float)
    ult = q.index[-1]; v12 = q.iloc[-12:].sum()
    serie = [[str(d.date()), round(float(x) / 1e6, 1)] for d, x in q.iloc[-12:].items()]
    return dict(id='reserva', serie=serie, un='R$ mi', nd=0, tipo='barra', fonte='CCEE', ref=str(ult.date()),
        valor=three(lambda l: mi(v12, l)),
        rotulo=three(lambda l: {'pt': 'Encargo de energia de reserva, 12 meses', 'en': 'Reserve energy charge, 12 months', 'es': 'Cargo de energía de reserva, 12 meses'}[l]),
        delta=three(lambda l: {'pt': f'{mi(float(q.iloc[-1]),l)} em {mlabel(ult,l)}', 'en': f'{mi(float(q.iloc[-1]),l)} in {mlabel(ult,l)}', 'es': f'{mi(float(q.iloc[-1]),l)} en {mlabel(ult,l)}'}[l]),
        leitura=three(lambda l: {'pt': 'Segurança de suprimento paga por todos no consumo; entra no custo de quem compra energia.',
                                 'en': 'Supply security paid for by all consumption; part of every buyer’s cost.',
                                 'es': 'Seguridad de suministro pagada por todo el consumo; entra en el costo de quien compra.'}[l]),
        periodo=three(lambda l: {'pt': '12 meses até ', 'en': '12 months through ', 'es': '12 meses hasta '}[l] + mlabel(ult, l)))

# Consumidores no varejo (CCEE)
def varejo():
    m = ccee_mensal('varejista_subclasse')
    q = m.groupby('mes').QUANTIDADE_ATIVO_VAREJISTA.sum().sort_index()
    ult = q.index[-1]; v = int(q.iloc[-1]); b = int(q.iloc[-13]) if len(q) >= 13 else int(q.iloc[0])
    serie = [[str(d.date()), int(x)] for d, x in q.iloc[-12:].items()]
    g = pct(v, b) if b else 0
    return dict(id='varejo', dir=1 if v > b else -1, serie=serie, un='', nd=0, tipo='linha', fonte='CCEE', ref=str(ult.date()),
        valor=three(lambda l: fmt(v, 0, l)),
        rotulo=three(lambda l: {'pt': 'Cargas representadas por comercializadores varejistas', 'en': 'Loads represented by retail suppliers', 'es': 'Cargas representadas por comercializadores minoristas'}[l]),
        delta=three(lambda l: {'pt': f'{sig(g,l)}% em 12 meses', 'en': f'{sig(g,l)}% in 12 months', 'es': f'{sig(g,l)}% en 12 meses'}[l]),
        leitura=three(lambda l: {'pt': 'Porta de entrada dos menores consumidores no mercado livre: mede o ritmo da migração.',
                                 'en': 'Gateway for smaller consumers into the free market: tracks the pace of migration.',
                                 'es': 'Puerta de entrada de los consumidores menores al mercado libre: mide el ritmo de migración.'}[l]),
        periodo=three(lambda l: mlabel(ult, l)))

for f in (pld, livre, varejo, liquidacao, ess, reserva, carga, ear, expansao, mmgd, corte, rede, leilao, tarifa, bandeira, cde):
    kpi(f)

dest = sys.argv[1] if len(sys.argv) > 1 else 'data/painel.json'
ordem = ['pld', 'livre', 'varejo', 'liquidacao', 'ess', 'reserva', 'carga', 'ear', 'rede', 'leilao', 'expansao', 'mmgd', 'corte', 'tarifa', 'bandeira', 'cde']
GRUPO = dict(pld='com', livre='com', varejo='com', liquidacao='com', ess='com', reserva='com', carga='op', ear='op', rede='tr', leilao='tr', expansao='ger', mmgd='ger', corte='ger', tarifa='dis', bandeira='dis', cde='dis')
antigos = {}
if os.path.exists(dest):
    try: antigos = {k['id']: k for k in json.load(open(dest))['kpis']}
    except Exception: pass
novos = {k['id']: k for k in kpis}
if len(novos) < 4:
    sys.exit(f'Nenhum indicador atualizado; painel mantido. Erros: {erros}')
final = [novos.get(i) or antigos.get(i) for i in ordem]
final = [dict(k, grupo=GRUPO[k['id']]) for k in final if k]
out = dict(gerado=dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%MZ'), kpis=final, erros=erros,
           mantidos=[i for i in ordem if i not in novos and i in antigos])
json.dump(out, open(dest, 'w'), ensure_ascii=False, indent=1)
print('atualizados:', list(novos), '| mantidos:', out['mantidos'], '| erros:', erros)
