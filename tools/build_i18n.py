import re, sys
SRC = '/home/user/alma-site/index.html'
s = open(SRC, encoding='utf-8').read()

# ---- 1. Language switcher + hreflang on the PT page (idempotent) ----
CSS = ("nav .lang{display:inline-flex;align-items:center;gap:0;margin-left:8px;border:1px solid rgba(255,255,255,.25);border-radius:999px;padding:2px}\n"
       "nav .lang a{display:inline-flex!important;padding:7px 10px;font-size:13px;font-weight:600;letter-spacing:.04em}\n"
       "nav .lang a[aria-current]{background:rgba(255,255,255,.14)}\n"
       "@media(max-width:560px){nav{flex-wrap:nowrap}nav .lang{margin-left:0}nav .lang a{padding:6px 7px;font-size:12px}nav a.btn{padding:0 11px;font-size:13px;margin-left:4px;white-space:nowrap;min-height:40px}}\n")
s=re.sub(r'nav \.lang\{.*?(?=nav a\.btn\{padding:0 18px)','',s,count=1,flags=re.S)
s=re.sub(r'/\*lang\*/.*?/\*/lang\*/\n','',s,flags=re.S)
BTN='nav a.btn{padding:0 18px;min-height:44px;margin-left:6px;color:#1b1007}\n'
assert BTN in s
s = s.replace(BTN, BTN + '/*lang*/' + CSS + '/*/lang*/\n', 1)
HREF = ('<link rel="alternate" hreflang="pt-BR" href="https://almaenergia.com.br/">\n'
        '<link rel="alternate" hreflang="en" href="https://almaenergia.com.br/en/">\n'
        '<link rel="alternate" hreflang="es" href="https://almaenergia.com.br/es/">\n'
        '<link rel="alternate" hreflang="x-default" href="https://almaenergia.com.br/">\n')
if 'hreflang' not in s:
    s = s.replace('<link rel="canonical" href="https://almaenergia.com.br/">\n',
                  '<link rel="canonical" href="https://almaenergia.com.br/">\n' + HREF, 1)
def lang_div(cur, prefix):
    ls = [('PT', 'pt-BR', prefix + './' if prefix else './'), ('EN', 'en', prefix + 'en/'), ('ES', 'es', prefix + 'es/')]
    out = []
    for code, hl, href in ls:
        cur_attr = ' aria-current="page"' if code == cur else ''
        out.append(f'<a href="{href}" hreflang="{hl}" lang="{hl}"{cur_attr}>{code}</a>')
    return '<span class="lang" aria-label="Idioma / Language / Idioma">' + ''.join(out) + '</span>'
s = re.sub(r'<span class="lang".*?</span>', '', s)
s = s.replace('</nav>', lang_div('PT', '') + '</nav>', 1)
s = s.replace('href="/" hreflang="pt-BR" lang', 'href="./" hreflang="pt-BR" lang').replace('href="/en/" hreflang="en" lang','href="en/" hreflang="en" lang').replace('href="/es/" hreflang="es" lang','href="es/" hreflang="es" lang')
open(SRC, 'w', encoding='utf-8').write(s)
PT = s

# ---- 2. Translations: (pt, en, es) ----
T = [
# head
('<html lang="pt-BR">', '<html lang="en">', '<html lang="es">'),
('<title>ALMA Energia | Consultoria em regulação e estratégia no setor elétrico</title>',
 '<title>ALMA Energia | Regulatory and strategy consulting for the Brazilian power sector</title>',
 '<title>ALMA Energia | Consultoría en regulación y estrategia en el sector eléctrico de Brasil</title>'),
('<meta property="og:title" content="ALMA Energia | Onde a técnica encontra a estratégia">',
 '<meta property="og:title" content="ALMA Energia | Where engineering meets strategy">',
 '<meta property="og:title" content="ALMA Energia | Donde la técnica se encuentra con la estrategia">'),
('<meta property="og:description" content="Consultoria em regulação, mercados e estratégia no setor elétrico brasileiro.">',
 '<meta property="og:description" content="Consulting in regulation, markets and strategy for the Brazilian power sector.">',
 '<meta property="og:description" content="Consultoría en regulación, mercados y estrategia para el sector eléctrico de Brasil.">'),
('<meta property="og:url" content="https://almaenergia.com.br/">',
 '<meta property="og:url" content="https://almaenergia.com.br/en/">',
 '<meta property="og:url" content="https://almaenergia.com.br/es/">'),
('<meta property="og:locale" content="pt_BR">', '<meta property="og:locale" content="en_US">', '<meta property="og:locale" content="es_ES">'),
('<link rel="canonical" href="https://almaenergia.com.br/">\n<link rel="alternate"',
 '<link rel="canonical" href="https://almaenergia.com.br/en/">\n<link rel="alternate"',
 '<link rel="canonical" href="https://almaenergia.com.br/es/">\n<link rel="alternate"'),
# header
('aria-label="ALMA Energia, início"', 'aria-label="ALMA Energia, home"', 'aria-label="ALMA Energia, inicio"'),
('<img src="logo.png"', '<img src="../logo.png"', '<img src="../logo.png"'),
('<a href="#atuacao">Atuação</a><a href="#para-quem">Para quem</a><a href="#contratar">Como contratar</a><a href="#casos">Casos</a><a href="#parcerias">Parcerias</a><a href="#carlos">Quem lidera</a>',
 '<a href="#atuacao">Expertise</a><a href="#para-quem">Clients</a><a href="#contratar">How to engage</a><a href="#casos">Cases</a><a href="#parcerias">Partners</a><a href="#carlos">Leadership</a>',
 '<a href="#atuacao">Áreas</a><a href="#para-quem">Clientes</a><a href="#contratar">Cómo contratar</a><a href="#casos">Casos</a><a href="#parcerias">Alianzas</a><a href="#carlos">Liderazgo</a>'),
('aria-current="page">PT</a>', '>PT</a>', '>PT</a>'),
('lang="en">EN</a>', 'lang="en" aria-current="page">EN</a>', 'lang="en">EN</a>'),
('lang="es">ES</a>', 'lang="es">ES</a>', 'lang="es" aria-current="page">ES</a>'),
# hero
('<h1>Onde a técnica encontra a estratégia.</h1>', '<h1>Where engineering meets strategy.</h1>', '<h1>Donde la técnica se encuentra con la estrategia.</h1>'),
('<p class="lead">Consultoria boutique em regulação, mercados e estratégia no setor elétrico. Estudos, pareceres, modelagem e contribuições regulatórias para quem precisa decidir com segurança, com atenção sênior do início ao fim.</p>',
 '<p class="lead">Independent boutique consultancy in regulation, markets and strategy for the Brazilian power sector. Studies, expert opinions, modeling and regulatory submissions for those who need to decide with confidence, with senior attention from start to finish.</p>',
 '<p class="lead">Consultoría boutique independiente en regulación, mercados y estrategia para el sector eléctrico de Brasil. Estudios, dictámenes, modelación y contribuciones regulatorias para quien necesita decidir con seguridad, con atención senior de principio a fin.</p>'),
('<div class="btns"><a class="btn s" href="#contratar">Como contratar</a></div>',
 '<div class="btns"><a class="btn s" href="#contratar">How to engage</a></div>',
 '<div class="btns"><a class="btn s" href="#contratar">Cómo contratar</a></div>'),
('<p class="agenda"><a class="btn p" href="#contato">Fale com a ALMA</a><span>Tem um desafio parecido? Conte o seu caso.</span></p>',
 '<p class="agenda"><a class="btn p" href="#contato">Talk to ALMA</a><span>Facing a similar challenge? Tell us about your case.</span></p>',
 '<p class="agenda"><a class="btn p" href="#contato">Hable con ALMA</a><span>¿Tiene un desafío parecido? Cuéntenos su caso.</span></p>'),
('<li>Coordenação do CIGRE-Brasil C5, Mercados e Regulação</li>', '<li>Coordinator of CIGRE-Brasil Study Committee C5, Markets and Regulation</li>', '<li>Coordinación del Comité C5 de CIGRE-Brasil, Mercados y Regulación</li>'),
('<li>Perito judicial no TJSP e no TJRJ</li>', '<li>Court-appointed expert in the São Paulo and Rio de Janeiro courts</li>', '<li>Perito judicial en los tribunales de São Paulo y Río de Janeiro</li>'),
('<li>Infraestrutura energética da COP30</li>', '<li>COP30 energy infrastructure</li>', '<li>Infraestructura energética de la COP30</li>'),
# facts
('<span>anos no setor elétrico, em ambientes públicos e privados, no Brasil e no exterior</span>', '<span>years in the power sector, in public and private settings, in Brazil and abroad</span>', '<span>años en el sector eléctrico, en entornos públicos y privados, en Brasil y en el exterior</span>'),
('<b>3,7 GW</b><span>de usinas solares que ajudou a conectar à rede como diretor técnico e regulatório da ABSOLAR</span>', '<b>3.7 GW</b><span>of solar plants he helped connect to the grid as Technical and Regulatory Director of ABSOLAR</span>', '<b>3,7 GW</b><span>de plantas solares que ayudó a conectar a la red como director técnico y regulatorio de ABSOLAR</span>'),
('<b>8 anos</b><span>na CCEE, 7 deles como gerente executivo de monitoramento do mercado, penalidades e informações</span>', '<b>8 years</b><span>at CCEE, Brazil\'s electricity trading chamber, 7 of them as Executive Manager for market monitoring, penalties and information</span>', '<b>8 años</b><span>en la CCEE, la cámara de comercialización de energía eléctrica de Brasil, 7 de ellos como gerente ejecutivo de monitoreo del mercado, penalidades e información</span>'),
('<div class="f"><b>Doutor</b><span>e mestre em Engenharia Elétrica (UNIFEI, COPPE/UFRJ), com MBA Executivo na Fundação Dom Cabral e Kellogg</span></div>', '<div class="f"><b>Doctorate</b><span>and master’s in Electrical Engineering (UNIFEI, COPPE/UFRJ), with an Executive MBA from Fundação Dom Cabral and Kellogg</span></div>', '<div class="f"><b>Doctor</b><span>y magíster en Ingeniería Eléctrica (UNIFEI, COPPE/UFRJ), con MBA Ejecutivo en la Fundação Dom Cabral y Kellogg</span></div>'),
('<small>Experiência construída em</small>', '<small>Experience built at</small>', '<small>Experiencia construida en</small>'),
# atuação
('<h2>Uma consultoria, quatro frentes de valor</h2>', '<h2>One consultancy, four areas of focus</h2>', '<h2>Una consultoría, cuatro frentes de valor</h2>'),
('<p class="lead">O setor elétrico é regulado, dinâmico e cheio de armadilhas técnicas. A ALMA atua na interseção entre regulação, mercados, engenharia e articulação institucional, de forma independente e sem conflitos de interesse.</p>',
 '<p class="lead">The power sector is regulated, dynamic and full of technical pitfalls. ALMA works where regulation, markets, engineering and institutional engagement meet, independently and free of conflicts of interest.</p>',
 '<p class="lead">El sector eléctrico es regulado, dinámico y lleno de trampas técnicas. ALMA actúa en la intersección entre regulación, mercados, ingeniería y articulación institucional, de forma independiente y sin conflictos de interés.</p>'),
('aria-label="Segmentos atendidos"', 'aria-label="Segments served"', 'aria-label="Segmentos atendidos"'),
('<h2>Para quem trabalhamos</h2>', '<h2>Who we work for</h2>', '<h2>Para quién trabajamos</h2>'),
('<p class="lead">Cada cliente chega com uma pergunta diferente. Estas são algumas das que a ALMA ajuda a responder.</p>',
 '<p class="lead">Every client arrives with a different question. These are some of the ones ALMA helps answer.</p>',
 '<p class="lead">Cada cliente llega con una pregunta distinta. Estas son algunas de las que ALMA ayuda a responder.</p>'),
('<h2>Por que a ALMA vai além da teoria</h2>', '<h2>Why ALMA goes beyond theory</h2>', '<h2>Por qué ALMA va más allá de la teoría</h2>'),
('<h2>Como contratar</h2>', '<h2>How to engage</h2>', '<h2>Cómo contratar</h2>'),
('<p class="lead">Formatos enxutos, com escopo claro desde a primeira conversa. Quem propõe é quem entrega.</p>',
 '<p class="lead">Lean formats, with a clear scope from the first conversation. The person who scopes the work is the person who does it.</p>',
 '<p class="lead">Formatos ágiles, con alcance claro desde la primera conversación. Quien propone es quien entrega.</p>'),
('<h2>Projetos de referência</h2>', '<h2>Selected work</h2>', '<h2>Proyectos de referencia</h2>'),
('<p class="lead">Casos que mostram profundidade técnica, alcance e resultado.</p>', '<p class="lead">Cases that show technical depth, reach and results.</p>', '<p class="lead">Casos que muestran profundidad técnica, alcance y resultados.</p>'),
('<h2>Parcerias</h2>', '<h2>Partners</h2>', '<h2>Alianzas</h2>'),
('<p class="lead">Para projetos que pedem mais braços ou outras especialidades, a ALMA trabalha ao lado de parceiros de confiança.</p>',
 '<p class="lead">For projects that need more hands or other specialties, ALMA works alongside trusted partners.</p>',
 '<p class="lead">Para proyectos que requieren más manos u otras especialidades, ALMA trabaja junto a socios de confianza.</p>'),
('<small>Consultoria parceira</small>', '<small>Partner consultancy</small>', '<small>Consultora asociada</small>'),
('<p>Consultoria de Brasília especializada em regulação técnica e econômica de indústrias de redes, como energia elétrica e saneamento, com atuação na América Latina, África e Europa.</p>',
 '<p>Brasília-based consultancy specialized in the technical and economic regulation of network industries such as electricity and sanitation, working in Latin America, Africa and Europe.</p>',
 '<p>Consultora de Brasilia especializada en regulación técnica y económica de industrias de redes, como electricidad y saneamiento, con actuación en América Latina, África y Europa.</p>'),
('<p>Consultoria regulatória independente para o setor elétrico, com representação junto a MME, ANEEL, CCEE, ONS e distribuidoras, e treinamentos sob medida para geradores e consumidores.</p>',
 '<p>Independent regulatory consultancy for the power sector, with representation before MME, ANEEL, CCEE, ONS and distribution utilities, and tailored training for generators and consumers.</p>',
 '<p>Consultora regulatoria independiente para el sector eléctrico, con representación ante MME, ANEEL, CCEE, ONS y distribuidoras, y capacitaciones a medida para generadores y consumidores.</p>'),
('<p>Consultoria em energia elétrica com estudos, pareceres e P&amp;D em regulação, tarifas, eficiência energética e mercado livre.</p>',
 '<p>Electricity consultancy with studies, expert opinions and R&amp;D in regulation, tariffs, energy efficiency and the free market.</p>',
 '<p>Consultora en energía eléctrica con estudios, dictámenes e I+D en regulación, tarifas, eficiencia energética y mercado libre.</p>'),
('<li>Assinatura de energia solar para residências e pequenos negócios</li>', '<li>Solar energy subscription for homes and small businesses</li>', '<li>Suscripción de energía solar para hogares y pequeños negocios</li>'),
('<li>Negociação direta entre empresas e geradores</li>', '<li>Direct negotiation between companies and generators</li>', '<li>Negociación directa entre empresas y generadores</li>'),
('<li>Hora Certa: comparador gratuito entre a Tarifa Branca e a Convencional</li>', '<li>Hora Certa: free comparison between Brazil\'s time-of-use and conventional tariffs</li>', '<li>Hora Certa: comparador gratuito entre la tarifa horaria y la convencional de Brasil</li>'),
# bio
('<img src="carlos.jpg"', '<img src="../carlos.jpg"', '<img src="../carlos.jpg"'),
('<figcaption>Carlos Dornellas · Fundador</figcaption>', '<figcaption>Carlos Dornellas · Founder</figcaption>', '<figcaption>Carlos Dornellas · Fundador</figcaption>'),
('<p class="lead">Fundador e consultor principal. Doutor e mestre em Engenharia Elétrica, com mais de 30 anos no núcleo do setor elétrico brasileiro e internacional, em regulação, mercados, planejamento, transição energética e articulação institucional.</p>',
 '<p class="lead">Founder and lead consultant. Doctorate and master\'s degree in Electrical Engineering, with more than 30 years at the core of the Brazilian and international power sector, in regulation, markets, planning, energy transition and institutional engagement.</p>',
 '<p class="lead">Fundador y consultor principal. Doctor y magíster en Ingeniería Eléctrica, con más de 30 años en el núcleo del sector eléctrico brasileño e internacional, en regulación, mercados, planificación, transición energética y articulación institucional.</p>'),
('<li>D.Sc. em Engenharia Elétrica, UNIFEI, e M.Sc., COPPE/UFRJ</li>', '<li>D.Sc. in Electrical Engineering, UNIFEI, and M.Sc., COPPE/UFRJ</li>', '<li>D.Sc. en Ingeniería Eléctrica, UNIFEI, y M.Sc., COPPE/UFRJ</li>'),
('<li>MBA Executivo, Fundação Dom Cabral, com módulo na Kellogg School of Management</li>', '<li>Executive MBA, Fundação Dom Cabral, with a module at the Kellogg School of Management</li>', '<li>MBA Ejecutivo, Fundação Dom Cabral, con módulo en la Kellogg School of Management</li>'),
('<li>Coordenador do Comitê de Estudos C5 do CIGRE-Brasil</li>', '<li>Coordinator of CIGRE-Brasil Study Committee C5</li>', '<li>Coordinador del Comité de Estudios C5 de CIGRE-Brasil</li>'),
('<li>Pesquisador colaborador da UFABC, plataforma Energ.IA</li>', '<li>Collaborating researcher at the Federal University of ABC (UFABC), Energ.IA platform</li>', '<li>Investigador colaborador de la Universidad Federal del ABC (UFABC), plataforma Energ.IA</li>'),
('<li>Perito judicial cadastrado no TJSP e no TJRJ</li>', '<li>Registered court-appointed expert in the São Paulo and Rio de Janeiro courts</li>', '<li>Perito judicial registrado en los tribunales de São Paulo y Río de Janeiro</li>'),
('<li>Consultor de infraestrutura energética da COP30 pela OEI</li>', '<li>COP30 energy infrastructure consultant for the OEI</li>', '<li>Consultor de infraestructura energética de la COP30 por la OEI</li>'),
# contact
('<h2>O próximo passo começa com uma conversa.</h2>', '<h2>The next step starts with a conversation.</h2>', '<h2>El próximo paso empieza con una conversación.</h2>'),
('<p class="lead">Conte em poucas linhas a decisão que você precisa tomar. A resposta vem com uma proposta de escopo, prazo e formato.</p>',
 '<p class="lead">Tell us in a few lines the decision you need to make. The reply comes with a proposed scope, timeline and format.</p>',
 '<p class="lead">Cuéntenos en pocas líneas la decisión que necesita tomar. La respuesta llega con una propuesta de alcance, plazo y formato.</p>'),
('<small>E-mail</small>', '<small>Email</small>', '<small>Correo</small>'),
('<small>Telefone e WhatsApp</small>', '<small>Phone and WhatsApp</small>', '<small>Teléfono y WhatsApp</small>'),
('<div><small>Base</small>São Paulo, com atendimento no Brasil e no exterior em português, inglês e espanhol</div>',
 '<div><small>Based in</small>São Paulo, serving clients in Brazil and abroad in Portuguese, English and Spanish</div>',
 '<div><small>Sede</small>São Paulo, con atención en Brasil y en el exterior en portugués, inglés y español</div>'),
('<label>Nome<input', '<label>Name<input', '<label>Nombre<input'),
('<label>Organização<input', '<label>Organization<input', '<label>Organización<input'),
('<label class="w">Tipo de organização<select', '<label class="w">Type of organization<select', '<label class="w">Tipo de organización<select'),
('<option>Investidor ou gerador</option><option>Transmissora</option><option>Distribuidora</option><option>Comercializadora ou GD</option><option>Indústria ou grande consumidor</option><option>Associação ou entidade setorial</option><option>Governo ou organismo multilateral</option><option>Escritório de advocacia</option><option>Outro</option>',
 '<option>Investor or generator</option><option>Transmission company</option><option>Distribution utility</option><option>Energy trader or distributed generation</option><option>Industry or large consumer</option><option>Association or industry body</option><option>Government or multilateral organization</option><option>Law firm</option><option>Other</option>',
 '<option>Inversor o generador</option><option>Transmisora</option><option>Distribuidora</option><option>Comercializadora o generación distribuida</option><option>Industria o gran consumidor</option><option>Asociación o entidad sectorial</option><option>Gobierno u organismo multilateral</option><option>Estudio jurídico</option><option>Otro</option>'),
('<label class="w">Qual decisão você precisa tomar?<textarea', '<label class="w">What decision do you need to make?<textarea', '<label class="w">¿Qué decisión necesita tomar?<textarea'),
('placeholder="Ex.: avaliar o risco regulatório de um projeto antes de investir"', 'placeholder="E.g. assess the regulatory risk of a project before investing"', 'placeholder="Ej.: evaluar el riesgo regulatorio de un proyecto antes de invertir"'),
('<label>Prazo<select id="prazo" name="prazo"><option>Este mês</option><option>Até 3 meses</option><option>Mais de 3 meses</option><option>Sem prazo definido</option></select></label>',
 '<label>Timeline<select id="prazo" name="prazo"><option>This month</option><option>Within 3 months</option><option>More than 3 months</option><option>No set deadline</option></select></label>',
 '<label>Plazo<select id="prazo" name="prazo"><option>Este mes</option><option>Hasta 3 meses</option><option>Más de 3 meses</option><option>Sin plazo definido</option></select></label>'),
('<label>Seu e-mail<input', '<label>Your email<input', '<label>Su correo<input'),
('<label class="w">Dados ou documentos que já existem<textarea', '<label class="w">Data or documents you already have<textarea', '<label class="w">Datos o documentos que ya existen<textarea'),
('placeholder="Ex.: estudo de viabilidade, contratos, nota técnica da ANEEL"', 'placeholder="E.g. feasibility study, contracts, ANEEL technical note"', 'placeholder="Ej.: estudio de viabilidad, contratos, nota técnica de ANEEL"'),
('type="submit">Enviar mensagem</button>', 'type="submit">Send message</button>', 'type="submit">Enviar mensaje</button>'),
('<span>ALMA Energia · Consultoria boutique em energia · São Paulo</span>', '<span>ALMA Energia · Boutique energy consultancy · São Paulo, Brazil</span>', '<span>ALMA Energia · Consultoría boutique en energía · São Paulo, Brasil</span>'),
# JS: fronts
("['Regulação e estratégia setorial','Inteligência regulatória, contribuições a consultas públicas da ANEEL e atuação perante MME, ONS e CCEE, para decidir com previsibilidade.']",
 "['Regulation and sector strategy','Regulatory intelligence, submissions to ANEEL public consultations and engagement with MME, ONS and CCEE, so decisions are made with predictability.']",
 "['Regulación y estrategia sectorial','Inteligencia regulatoria, contribuciones a consultas públicas de ANEEL y actuación ante MME, ONS y CCEE, para decidir con previsibilidad.']"),
("['Mercados e modelos de negócio','Contratos, preços e competição, com modelagem técnico-econômico-financeira de projetos e leilões e desenho de novos arranjos.']",
 "['Markets and business models','Contracts, pricing and competition, with techno-economic and financial modeling of projects and auctions and design of new arrangements.']",
 "['Mercados y modelos de negocio','Contratos, precios y competencia, con modelación técnico-económico-financiera de proyectos y subastas y diseño de nuevos esquemas.']"),
("['Transição energética e inovação','Renováveis, armazenamento, eletrificação e descarbonização da indústria convertidos em estratégias viáveis.']",
 "['Energy transition and innovation','Renewables, storage, electrification and industrial decarbonization turned into viable strategies.']",
 "['Transición energética e innovación','Renovables, almacenamiento, electrificación y descarbonización de la industria convertidos en estrategias viables.']"),
("['Capacitação e inteligência aplicada','Treinamentos executivos, workshops e painéis de decisão para equipes e lideranças.']",
 "['Training and applied intelligence','Executive training, workshops and decision dashboards for teams and leadership.']",
 "['Capacitación e inteligencia aplicada','Capacitación ejecutiva, talleres y tableros de decisión para equipos y líderes.']"),
("['Geração','Transmissão','Distribuição','Comercialização','Renováveis','Armazenamento','Gás natural e GNL','Hidrogênio verde','Mobilidade elétrica','Mercado livre']",
 "['Generation','Transmission','Distribution','Energy trading','Renewables','Storage','Natural gas and LNG','Green hydrogen','Electric mobility','Free market']",
 "['Generación','Transmisión','Distribución','Comercialización','Renovables','Almacenamiento','Gas natural y GNL','Hidrógeno verde','Movilidad eléctrica','Mercado libre']"),
# who
("['Investidores e geradores','Antes de investir, entender o que as regras fazem com o retorno.',['Qual o risco regulatório deste projeto ou aquisição?','Como o curtailment e as restrições de transmissão afetam a receita?','Vale entrar neste leilão, e com qual estratégia de lance?']]",
 "['Investors and generators','Before investing, understand what the rules do to returns.',['What is the regulatory risk of this project or acquisition?','How do curtailment and transmission constraints affect revenue?','Is this auction worth entering, and with what bidding strategy?']]",
 "['Inversores y generadores','Antes de invertir, entender qué hacen las reglas con el retorno.',['¿Cuál es el riesgo regulatorio de este proyecto o adquisición?','¿Cómo afectan el curtailment y las restricciones de transmisión a los ingresos?','¿Conviene entrar en esta subasta, y con qué estrategia de oferta?']]"),
("['Transmissão e distribuição','Receita, tarifa e obrigações traduzidas em números defensáveis.',['Como uma mudança de metodologia tarifária afeta a receita permitida?','Qual o impacto da geração distribuída e da abertura do mercado na rede?','Como sustentar tecnicamente um pleito perante a ANEEL?']]",
 "['Transmission and distribution','Revenue, tariffs and obligations translated into defensible numbers.',['How does a change in tariff methodology affect allowed revenue?','What is the impact of distributed generation and market opening on the grid?','How to make a technically sound case before ANEEL?']]",
 "['Transmisión y distribución','Ingresos, tarifas y obligaciones traducidos en números defendibles.',['¿Cómo afecta un cambio de metodología tarifaria al ingreso permitido?','¿Cuál es el impacto de la generación distribuida y de la apertura del mercado en la red?','¿Cómo sustentar técnicamente un pedido ante ANEEL?']]"),
("['Comercializadoras e GD','Posicionamento num mercado que muda a cada nota técnica.',['O que a abertura da baixa tensão muda na nossa carteira?','Como precificar contratos com risco de submercado e de preço?','Que contribuição levar à consulta pública em andamento?']]",
 "['Traders and distributed generation','Positioning in a market that changes with every technical note.',['What does opening the low-voltage market change in our portfolio?','How to price contracts with submarket and price risk?','What submission should we bring to the ongoing public consultation?']]",
 "['Comercializadoras y generación distribuida','Posicionamiento en un mercado que cambia con cada nota técnica.',['¿Qué cambia en nuestra cartera la apertura de la baja tensión?','¿Cómo poner precio a contratos con riesgo de submercado y de precio?','¿Qué contribución llevar a la consulta pública en curso?']]"),
("['Indústria e grandes consumidores','Energia como custo, risco e rota de descarbonização.',['Mercado livre, autoprodução ou contrato de longo prazo?','Qual a rota de descarbonização viável para o nosso calor de processo?','Como reduzir a exposição a encargos e a mudanças tarifárias?']]",
 "['Industry and large consumers','Energy as cost, risk and a decarbonization pathway.',['Free market, self-generation or a long-term contract?','What is the viable decarbonization pathway for our process heat?','How to reduce exposure to sector charges and tariff changes?']]",
 "['Industria y grandes consumidores','La energía como costo, riesgo y ruta de descarbonización.',['¿Mercado libre, autoproducción o contrato de largo plazo?','¿Cuál es la ruta de descarbonización viable para nuestro calor de proceso?','¿Cómo reducir la exposición a cargos y a cambios tarifarios?']]"),
("['Associações, governo e multilaterais','Base técnica para políticas, posicionamentos e programas.',['Como medir o avanço da transição energética numa região?','Qual a posição técnica do setor nesta consulta pública?','Como capacitar equipes para o novo desenho de mercado?']]",
 "['Associations, government and multilaterals','A technical basis for policies, positions and programs.',['How to measure progress of the energy transition in a region?','What is the sector\\'s technical position in this public consultation?','How to train teams for the new market design?']]",
 "['Asociaciones, gobierno y multilaterales','Base técnica para políticas, posiciones y programas.',['¿Cómo medir el avance de la transición energética en una región?','¿Cuál es la posición técnica del sector en esta consulta pública?','¿Cómo capacitar equipos para el nuevo diseño de mercado?']]"),
# why
("['Visão sênior','Mais de 30 anos no setor reduzem curvas de aprendizado, antecipam riscos e aceleram decisões.']",
 "['Senior perspective','More than 30 years in the sector shorten learning curves, anticipate risks and speed up decisions.']",
 "['Visión senior','Más de 30 años en el sector acortan curvas de aprendizaje, anticipan riesgos y aceleran decisiones.']"),
("['Leitura transversal','Técnica, economia, regulação, mercado e estratégia numa só análise, sem visão parcial nem retrabalho.']",
 "['Cross-cutting view','Engineering, economics, regulation, markets and strategy in a single analysis, with no partial view and no rework.']",
 "['Lectura transversal','Técnica, economía, regulación, mercado y estrategia en un solo análisis, sin visión parcial ni retrabajo.']"),
("['Autoridade institucional','Interlocução reconhecida com os principais agentes e fóruns do setor, que fortalece posicionamentos.']",
 "['Institutional standing','Recognized dialogue with the sector\\'s main players and forums, which strengthens positions.']",
 "['Autoridad institucional','Interlocución reconocida con los principales actores y foros del sector, que fortalece posiciones.']"),
("['Entrega com densidade','Profundidade técnica com aplicação prática: cada recomendação já nasce pronta para virar ação.']",
 "['Depth that delivers','Technical depth with practical application: every recommendation is ready to be acted on.']",
 "['Entrega con densidad','Profundidad técnica con aplicación práctica: cada recomendación nace lista para convertirse en acción.']"),
# hire
("['Escopo e preço fechados','Estudo ou parecer','Uma pergunta, um prazo, uma entrega: diagnóstico regulatório, modelagem de projeto ou leilão, nota técnica.']",
 "['Fixed scope and price','Study or expert opinion','One question, one deadline, one deliverable: regulatory diagnosis, project or auction modeling, technical note.']",
 "['Alcance y precio cerrados','Estudio o dictamen','Una pregunta, un plazo, una entrega: diagnóstico regulatorio, modelación de proyecto o subasta, nota técnica.']"),
("['Mensal','Assessoria contínua','Acompanhamento da agenda regulatória, apoio a decisões e leitura de cada nova norma para a diretoria.']",
 "['Monthly','Ongoing advisory','Tracking of the regulatory agenda, decision support and a reading of each new rule for the board.']",
 "['Mensual','Asesoría continua','Seguimiento de la agenda regulatoria, apoyo a decisiones y lectura de cada nueva norma para la dirección.']"),
("['Por consulta','Contribuição a consulta pública','Análise da proposta da ANEEL e redação da contribuição técnica, sozinha ou com outros agentes.']",
 "['Per consultation','Public consultation submission','Analysis of the ANEEL proposal and drafting of the technical submission, alone or with other players.']",
 "['Por consulta','Contribución a consulta pública','Análisis de la propuesta de ANEEL y redacción de la contribución técnica, sola o con otros actores.']"),
("['Independente','Due diligence, perícia e validação','Revisão independente de premissas, modelos e riscos para investimento, financiamento, arbitragem ou processo judicial.']",
 "['Independent','Due diligence, expert witness and validation','Independent review of assumptions, models and risks for investment, financing, arbitration or litigation.']",
 "['Independiente','Due diligence, peritaje y validación','Revisión independiente de supuestos, modelos y riesgos para inversión, financiamiento, arbitraje o proceso judicial.']"),
("[['Conversa inicial','Sobre a decisão, o prazo e os dados disponíveis'],['Proposta','Escopo, entregáveis, prazo e preço por escrito'],['Execução','Conduzida diretamente pelo consultor principal'],['Entrega','Recomendação pronta para a decisão, com apoio na apresentação']]",
 "[['First conversation','About the decision, the deadline and the data available'],['Proposal','Scope, deliverables, timeline and price in writing'],['Execution','Led directly by the lead consultant'],['Delivery','A recommendation ready for the decision, with support in presenting it']]",
 "[['Conversación inicial','Sobre la decisión, el plazo y los datos disponibles'],['Propuesta','Alcance, entregables, plazo y precio por escrito'],['Ejecución','Conducida directamente por el consultor principal'],['Entrega','Recomendación lista para la decisión, con apoyo en la presentación']]"),
# cases
("['COP30: energia para o maior evento do planeta','Avaliação técnica da infraestrutura energética temporária da COP30 em Belém: geração, telemetria, redundância e resiliência.']",
 "['COP30: power for the world\\'s largest event','Technical assessment of the temporary energy infrastructure of COP30 in Belém: generation, telemetry, redundancy and resilience.']",
 "['COP30: energía para el mayor evento del planeta','Evaluación técnica de la infraestructura energética temporal de la COP30 en Belém: generación, telemetría, redundancia y resiliencia.']"),
("['ONS e CCEE: recontabilização de alto valor','Solução de impasse financeiro de grande magnitude na recontabilização de um gerador, entre operação, regulação e liquidação.']",
 "['ONS and CCEE: high-value settlement review','Resolution of a large financial deadlock in the settlement recalculation of a generator, across system operation, regulation and settlement.']",
 "['ONS y CCEE: recontabilización de alto valor','Solución de un impasse financiero de gran magnitud en la recontabilización de un generador, entre operación, regulación y liquidación.']"),
("['Perícia judicial em contrato de comercialização','Perito judicial em disputa de alto valor entre comercializadora e consumidor, com laudo determinante para o desfecho.']",
 "['Expert witness in a power supply contract','Court-appointed expert in a high-value dispute between an energy trader and a consumer, with a report decisive for the outcome.']",
 "['Peritaje judicial en contrato de comercialización','Perito judicial en una disputa de alto valor entre comercializadora y consumidor, con dictamen determinante para el desenlace.']"),
("['Perícia judicial em compartilhamento de postes','Perito judicial em disputa entre distribuidora e empresa de telecomunicações sobre o preço de uso dos postes, com análise da regulação da ANEEL e da Anatel e da metodologia de precificação.']",
 "['Expert witness in utility pole sharing','Court-appointed expert in a dispute between a distribution utility and a telecom company over the price of pole use, analyzing ANEEL and Anatel regulation and the pricing methodology.']",
 "['Peritaje judicial en uso compartido de postes','Perito judicial en una disputa entre distribuidora y empresa de telecomunicaciones sobre el precio de uso de los postes, con análisis de la regulación de ANEEL y Anatel y de la metodología de precios.']"),
("['Repotenciação de parque eólico','Estruturação regulatória e estratégica da repotenciação para um gerador, entre licenciamento, contratos e modelagem de negócio.']",
 "['Wind farm repowering','Regulatory and strategic structuring of a repowering for a generator, across permitting, contracts and business modeling.']",
 "['Repotenciación de parque eólico','Estructuración regulatoria y estratégica de la repotenciación para un generador, entre licencias, contratos y modelación de negocio.']"),
("['Indicadores da transição energética','Metodologia de monitoramento da transição energética adotada para apoiar políticas públicas regionais.']",
 "['Energy transition indicators','A methodology for monitoring the energy transition, adopted to support regional public policy.']",
 "['Indicadores de la transición energética','Metodología de monitoreo de la transición energética adoptada para apoyar políticas públicas regionales.']"),
("['Formação executiva no Brasil e na África','Capacitação de executivos e especialistas do setor elétrico no Brasil e no continente africano.']",
 "['Executive training in Brazil and Africa','Training of power sector executives and specialists in Brazil and across Africa.']",
 "['Formación ejecutiva en Brasil y África','Capacitación de ejecutivos y especialistas del sector eléctrico en Brasil y en el continente africano.']"),
("['Descarbonização da indústria','Para um instituto de transição energética, participação no consórcio que constrói um modelo técnico-econômico das rotas de descarbonização da indústria brasileira.']",
 "['Industrial decarbonization','For an energy transition institute, part of the consortium building a techno-economic model of decarbonization pathways for Brazilian industry.']",
 "['Descarbonización de la industria','Para un instituto de transición energética, participación en el consorcio que construye un modelo técnico-económico de las rutas de descarbonización de la industria brasileña.']"),
("['Complexos solares e distribuidora','Para uma gestora de investimentos em energia solar, assessoria técnico-regulatória na interlocução com a distribuidora, com relatório executivo e dossiê técnico dos empreendimentos.']",
 "['Solar complexes and the utility','For a solar investment manager, technical and regulatory advice in dealings with the distribution utility, with an executive report and a technical dossier of the projects.']",
 "['Complejos solares y distribuidora','Para una gestora de inversiones en energía solar, asesoría técnico-regulatoria en la interlocución con la distribuidora, con informe ejecutivo y dossier técnico de los proyectos.']"),
# timeline
("['Cepel','Gerente de projetos de P&D aplicado',1995.92,2000.42],['Duke Energy','Gerente de assuntos regulatórios',2000.42,2009.67],['Diferencial Energia','Diretor técnico e regulatório',2009.83,2013.67],['CCEE','Gerente executivo de Monitoramento, Gestão de Penalidades e Informações',2014.83,2021.75,0,2013.67,'Antes, gerente de atendimento aos agentes (2013–2014)'],['ABSOLAR','Diretor técnico e regulatório',2021.83,2025.17],['CIGRE-Brasil','Coordenador do Comitê C5, mercados e regulação',2022.58,2027,2],['ALMA Energia','Fundador e consultor principal',2025.17,2027,1],['OEI · COP30','Consultor de infraestrutura energética',2025.58,2026.17]]",
 "['Cepel','Applied R&D Project Manager',1995.92,2000.42],['Duke Energy','Regulatory Affairs Manager',2000.42,2009.67],['Diferencial Energia','Technical and Regulatory Director',2009.83,2013.67],['CCEE','Executive Manager, Market Monitoring, Penalties and Information',2014.83,2021.75,0,2013.67,'Previously Customer Service Manager (2013–2014)'],['ABSOLAR','Technical and Regulatory Director',2021.83,2025.17],['CIGRE-Brasil','Coordinator, Study Committee C5, markets and regulation',2022.58,2027,2],['ALMA Energia','Founder and Principal Consultant',2025.17,2027,1],['OEI · COP30','Energy Infrastructure Consultant',2025.58,2026.17]]",
 "['Cepel','Gerente de proyectos de I+D aplicado',1995.92,2000.42],['Duke Energy','Gerente de asuntos regulatorios',2000.42,2009.67],['Diferencial Energia','Director técnico y regulatorio',2009.83,2013.67],['CCEE','Gerente ejecutivo de Monitoreo, Gestión de Penalidades e Información',2014.83,2021.75,0,2013.67,'Antes, gerente de atención a los agentes (2013–2014)'],['ABSOLAR','Director técnico y regulatorio',2021.83,2025.17],['CIGRE-Brasil','Coordinador del Comité C5, mercados y regulación',2022.58,2027,2],['ALMA Energia','Fundador y consultor principal',2025.17,2027,1],['OEI · COP30','Consultor de infraestructura energética',2025.58,2026.17]]"),("b=t[4]?'hoje':", "b=t[4]?'today':", "b=t[4]?'hoy':"),
# form JS
("$('ok').textContent='Preencha nome, e-mail e a decisão a tomar.'", "$('ok').textContent='Please fill in your name, email and the decision to be made.'", "$('ok').textContent='Complete nombre, correo y la decisión a tomar.'"),
("const body=`Nome: ${v('nome')}\\nOrganização: ${v('org')}\\nTipo: ${v('tipo')}\\nE-mail: ${v('email')}\\nPrazo: ${v('prazo')}\\n\\nDecisão a tomar:\\n${v('dec')}\\n\\nDados disponíveis:\\n${v('dados')}`",
 "const body=`Name: ${v('nome')}\\nOrganization: ${v('org')}\\nType: ${v('tipo')}\\nEmail: ${v('email')}\\nTimeline: ${v('prazo')}\\n\\nDecision to be made:\\n${v('dec')}\\n\\nData available:\\n${v('dados')}`",
 "const body=`Nombre: ${v('nome')}\\nOrganización: ${v('org')}\\nTipo: ${v('tipo')}\\nCorreo: ${v('email')}\\nPlazo: ${v('prazo')}\\n\\nDecisión a tomar:\\n${v('dec')}\\n\\nDatos disponibles:\\n${v('dados')}`"),
("encodeURIComponent('Contato pelo site: '", "encodeURIComponent('Website contact: '", "encodeURIComponent('Contacto desde el sitio: '"),
("const okmsg='Mensagem enviada. Obrigado! Vamos responder no e-mail que você informou.'",
 "const okmsg='Message sent. Thank you! We will reply to the email address you provided.'",
 "const okmsg='Mensaje enviado. ¡Gracias! Responderemos al correo que usted indicó.'"),
("$('ok').textContent='Enviando...'", "$('ok').textContent='Sending...'", "$('ok').textContent='Enviando...'"),
("'Não foi possível enviar agora. <a href=\"'+mail+'\">Envie pelo seu e-mail</a> ou escreva para contato@almaenergia.com.br.'",
 "'We could not send it right now. <a href=\"'+mail+'\">Send it from your email</a> or write to contato@almaenergia.com.br.'",
 "'No fue posible enviarlo ahora. <a href=\"'+mail+'\">Envíelo desde su correo</a> o escriba a contato@almaenergia.com.br.'"),
# media section
('<a href="#midia">Na mídia</a>','<a href="#midia">In the media</a>','<a href="#midia">En los medios</a>'),
('<h2>Na mídia e publicações</h2>','<h2>Media and publications</h2>','<h2>Medios y publicaciones</h2>'),
('Entrevistas, palestras e trabalhos técnicos ao longo de três décadas no setor elétrico.','Interviews, talks and technical papers across three decades in the power sector.','Entrevistas, conferencias y trabajos técnicos a lo largo de tres décadas en el sector eléctrico.'),
('<h3>Na imprensa</h3>','<h3>In the press</h3>','<h3>En la prensa</h3>'),
('<h3>Palestras e eventos</h3>','<h3>Talks and events</h3>','<h3>Conferencias y eventos</h3>'),
('<h3 class="h3b">Autoria</h3>','<h3 class="h3b">Authorship</h3>','<h3 class="h3b">Autoría</h3>'),
('matérias</summary>','more articles</summary>','artículos más</summary>'),
('<summary>Ver mais publicações</summary>','<summary>See more publications</summary>','<summary>Ver más publicaciones</summary>'),
('Capítulo de livro · Elsevier','Book chapter · Elsevier','Capítulo de libro · Elsevier'),
(', em Advances in Safety and Reliability',', in Advances in Safety and Reliability',', en Advances in Safety and Reliability'),
('<summary>Ver mais</summary>','<summary>See more</summary>','<summary>Ver más</summary>'),
('<summary>Ver mais ','<summary>See ','<summary>Ver '),
('Mais de 40 artigos e trabalhos técnicos, incluindo IEEE, SNPTEE e SEPOPE.','More than 40 papers and technical works, including IEEE, SNPTEE and SEPOPE.','Más de 40 artículos y trabajos técnicos, incluidos IEEE, SNPTEE y SEPOPE.'),
('Folhapress (via Jornal do Comércio)','Folhapress (via Jornal do Comércio)','Folhapress (vía Jornal do Comércio)'),
('Painel “Mercados em Transição”','“Markets in Transition” panel','Panel “Mercados en Transición”'),
('Painel sobre consumidor, geração distribuída e mercado livre','Panel on consumers, distributed generation and the free market','Panel sobre consumidor, generación distribuida y mercado libre'),
('Transição energética e ODS 7: sinergia entre energia solar e eólica (com vídeo)','Energy transition and SDG 7: synergy between solar and wind (with video)','Transición energética y ODS 7: sinergia entre energía solar y eólica (con video)'),
('Abertura, moderação do painel “Potencializando seu negócio de solar FV” e encerramento, Porto Alegre','Opening, moderation of the “Boosting your solar PV business” panel and closing remarks, Porto Alegre','Apertura, moderación del panel “Potenciando su negocio solar FV” y cierre, Porto Alegre'),
('>vídeo do painel<','>panel video<','>video del panel<'),
('Painel “Derrubando barreiras”: a aproximação entre o ACL e o ACR','“Breaking down barriers” panel: bringing the free and regulated markets closer','Panel “Derribando barreras”: el acercamiento entre el mercado libre y el regulado'),
('Audiência pública da Comissão de Infraestrutura sobre o PL 576/2021 (eólicas offshore)','Public hearing of the Infrastructure Committee on Bill 576/2021 (offshore wind)','Audiencia pública de la Comisión de Infraestructura sobre el PL 576/2021 (eólica marina)'),
('O consumo de energia durante a pandemia','Electricity consumption during the pandemic','El consumo de energía durante la pandemia'),
('Revista FotoVolt','FotoVolt magazine','Revista FotoVolt'),
('Coluna “Fios e Fatos”, como em “Energia solar e distribuidoras: uma relação que precisa evoluir”','“Fios e Fatos” column, e.g. “Solar energy and distribution utilities: a relationship that needs to evolve”','Columna “Fios e Fatos”, como “Energía solar y distribuidoras: una relación que necesita evolucionar”'),
('Indicadores de Segurança do Mercado, enviados à ANEEL','Market Security Indicators, submitted to ANEEL','Indicadores de Seguridad del Mercado, enviados a ANEEL'),
('Tese de doutorado · UNIFEI','Doctoral thesis · UNIFEI','Tesis doctoral · UNIFEI'),
('Revista Eletroevolução','Eletroevolução journal','Revista Eletroevolução'),
(', entre outros artigos de 1997 a 2002',', among other papers from 1997 to 2002',', entre otros artículos de 1997 a 2002'),
(' · vídeo</small>',' · video</small>',' · video</small>'),
# insta strip (as seções #novidades e #insta são geradas por tools/insta.py a partir de data/instagram.json: rode insta.py depois deste script)
('<h2>No Instagram</h2>','<h2>On Instagram</h2>','<h2>En Instagram</h2>'),
('Vídeos curtos sobre regulação e mercado. Siga ','Short videos on regulation and markets. Follow ','Videos cortos sobre regulación y mercado. Siga '),
('src="media/reels/','src="../media/reels/','src="../media/reels/'),
('Contribuição conjunta à Consulta Pública 43/2026 da ANEEL, sobre geração compartilhada','Joint submission to ANEEL Public Consultation 43/2026 on shared generation','Contribución conjunta a la Consulta Pública 43/2026 de ANEEL sobre generación compartida'),
('O subsídio da GD pode cair 44,4%: diagnóstico da carteira antes do prazo de junho de 2027','The DG subsidy may fall 44.4%: portfolio diagnosis before the June 2027 deadline','El subsidio a la GD puede caer 44,4%: diagnóstico de la cartera antes del plazo de junio de 2027'),
('Com a Illuminatio: compradores qualificados para quem gera energia distribuída','With Illuminatio: qualified buyers for distributed generators','Con Illuminatio: compradores calificados para quien genera energía distribuida'),
('<span class="kick">Exclusivo</span>','<span class="kick">Exclusive</span>','<span class="kick">Exclusivo</span>'),
('<h2>Três índices do setor elétrico que só a ALMA calcula</h2>','<h2>Three power sector indices only ALMA calculates</h2>','<h2>Tres índices del sector eléctrico que solo ALMA calcula</h2>'),
('<small>Parceria editorial</small>','<small>Editorial partnership</small>','<small>Alianza editorial</small>'),
('<p class="lead">Calculados pela ALMA com bases oficiais abertas da ANEEL, com dados de dezembro de 2026. Cada um responde a uma pergunta que investidores, geradores e reguladores fazem, e que nenhum painel público responde com um número.</p>','<p class="lead">Calculated by ALMA from open official ANEEL data, as of December 2026. Each answers a question investors, generators and regulators ask, which no public dashboard answers with a single number.</p>','<p class="lead">Calculados por ALMA con bases oficiales abiertas de la ANEEL, con datos de diciembre de 2026. Cada uno responde una pregunta que inversores, generadores y reguladores hacen, y que ningún panel público responde con un número.</p>'),
('<span class="kmn">Mais de vinte indicadores de rede, mercado e transição energética, com a leitura da ALMA.</span>','<span class="kmn">More than twenty indicators on the grid, the market and the energy transition, with ALMA’s reading.</span>','<span class="kmn">Más de veinte indicadores de red, mercado y transición energética, con la lectura de ALMA.</span>'),
('<a class="btn p" href="#contato">Fale com a ALMA</a><a class="btn s" href="painel/">','<a class="btn p" href="#contato">Talk to ALMA</a><a class="btn s" href="painel/">','<a class="btn p" href="#contato">Hable con ALMA</a><a class="btn s" href="painel/">'),
('href="painel/">Ver o painel completo</a>','href="painel/">See the full dashboard</a>','href="painel/">Ver el panel completo</a>'),
('<p>Carlos Dornellas assina a coluna Fios &amp; Fatos na FotoVolt, revista da Aranda Editora dedicada à energia solar fotovoltaica. A coluna traduz regulação e mercado em decisões para quem investe, integra e opera.</p>','<p>Carlos Dornellas writes the column Fios &amp; Fatos (Wires &amp; Facts) in FotoVolt, Aranda Editora’s magazine on solar photovoltaics. The column turns regulation and markets into decisions for those who invest, integrate and operate.</p>','<p>Carlos Dornellas firma la columna Fios &amp; Fatos (Cables y Hechos) en FotoVolt, revista de Aranda Editora dedicada a la energía solar fotovoltaica. La columna traduce regulación y mercado en decisiones para quien invierte, integra y opera.</p>'),
('>Ler a coluna da edição mais recente (nov./dez. 2026, p. 39)</a>','>Read the column in the latest issue (Nov/Dec 2026, p. 39, in Portuguese)</a>','>Leer la columna de la edición más reciente (nov./dic. 2026, p. 39, en portugués)</a>'),
('<p class="sub"><b>IllumiNexo</b>, a solução da Illuminatio para geração distribuída, que conecta quem gera energia a quem consome:</p>','<p class="sub"><b>IllumiNexo</b>, Illuminatio\'s distributed generation solution, connecting those who generate energy with those who consume it:</p>','<p class="sub"><b>IllumiNexo</b>, la solución de Illuminatio para generación distribuida, que conecta a quien genera energía con quien la consume:</p>'),
('>Agende 30 min com a ALMA</a>','>Book 30 min with ALMA</a>','>Agende 30 min con ALMA</a>'),
('<span>Prefere conversar por vídeo? Escolha um horário de 30 minutos com Carlos Dornellas, de terça a quinta. São poucos horários por semana.</span>','<span>Prefer a video call? Pick a 30-minute slot with Carlos Dornellas, Tuesday to Thursday. Only a few slots each week.</span>','<span>¿Prefiere hablar por video? Elija un horario de 30 minutos con Carlos Dornellas, de martes a jueves. Hay pocos horarios por semana.</span>'),
]

def build(idx, lang):
    out = PT
    for row in T:
        pt, tr = row[0], row[idx]
        n = out.count(pt)
        if n == 0:
            sys.exit(f'[{lang}] not found: {pt[:90]}')
        out = out.replace(pt, tr)
    # meta description
    desc = {'en': 'ALMA Energia, an independent boutique consultancy in regulation, markets and strategy for the Brazilian power sector. Studies, expert opinions, modeling and regulatory submissions.',
            'es': 'ALMA Energia, consultoría boutique independiente en regulación, mercados y estrategia para el sector eléctrico de Brasil. Estudios, dictámenes, modelación y contribuciones regulatorias.'}[lang]
    out = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{desc}">', out, 1)
    out = re.sub(r'<script type="application/ld\+json">.*?</script>\n', '', out, 1, flags=re.S)
    out = out.replace('href="./" hreflang="pt-BR" lang','href="../" hreflang="pt-BR" lang').replace('href="en/" hreflang="en" lang','href="../en/" hreflang="en" lang').replace('href="es/" hreflang="es" lang','href="../es/" hreflang="es" lang')
    MON = {'en': dict(zip('jan fev mar abr mai jun jul ago set out nov dez'.split(), 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split())),
           'es': dict(zip('jan fev mar abr mai jun jul ago set out nov dez'.split(), 'ene feb mar abr may jun jul ago sep oct nov dic'.split()))}[lang]
    out = re.sub(r'· (jan|fev|mar|abr|mai|jun|jul|ago|set|out|nov|dez)\. (\d{4})</small>', lambda m: f'· {MON[m.group(1)]}. {m.group(2)}</small>', out)
    return out

import os
for i, lang in ((1, 'en'), (2, 'es')):
    os.makedirs(f'/home/user/alma-site/{lang}', exist_ok=True)
    open(f'/home/user/alma-site/{lang}/index.html', 'w', encoding='utf-8').write(build(i, lang))
print('ok')
