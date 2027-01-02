"""Escolha do título principal do OCR, sem usar o nome do arquivo ou dados de partes."""
from datetime import date
from typing import NamedTuple
import re
import unicodedata

import universal
from titulos_conteudo import TERMS, LINKS, Titles, unique_date


def key(value):
    return ''.join(c for c in unicodedata.normalize('NFD', value.upper())
                   if not unicodedata.combining(c))


# Núcleos e qualificadores combináveis. Os assuntos não são pares fixos com os tipos.
HEADS = '''contrato instrumento aditivo termo ata relatório plano programa projeto proposta
declaração certidão autorização comunicado requerimento memorando parecer laudo edital
manual guia regulamento política protocolo certificado acordo convênio distrato
notificação carta procuração orçamento ficha recibo pedido boletim demonstrativo
atestado memorial estudo resolução solicitação formulário
informe portaria avaliação procedimento instrução bilhete cronograma mapa roteiro
inventário caderno catálogo pauta cartilha tutorial instruções apresentação prospecto'''.split()
WORDS = {**TERMS, **{key(w):w for w in HEADS + '''particular público privada privado
promessa permuta cessão direitos compromisso acordo prestação compra venda
doação garantia empréstimo financiamento parceria confidencialidade responsabilidade
quitação uso autorização imagem bens imóveis imóvel comercial residencial
técnico técnica ambiental vistoria entrega instalação segurança dados proteção
inspeção pesquisa análise impacto riscos gestão acesso operação operações
preventiva acompanhamento execução transporte participação avaliação
qualidade entrada saída recursos equipamento equipamentos máquinas
adequação auditoria elétrica elétricas instalações monitoramento geral
obrigação obrigações avaliação aquisição distribuição fornecimento
usuário usuários utilização configuração referência rápida rápido treinamento
operador proprietário montagem serviço serviços produto produtos especificações
técnicas controlador sistema dispositivo sensor central impressora monitor
temperatura pressão energia rede redes conexão iluminação software atualização'''.split()}}
ROOTS = {key(w) for w in HEADS}
LINK = LINKS | {'EM','COM','NA','NO','NAS','NOS','SOBRE'}


class Heading(NamedTuple):
    line: int
    kind: str
    titles: Titles


# Vocábulos produtivos de assunto só entram quando corroborados no corpo.
ACTION = re.compile(r'[A-Z]{3,}(?:CAO|COES|MENTO|MENTOS|AGEM|AGENS|IZACAO|NCIA|LOGIA|ISMO)$')
MONTHS = 'JANEIRO FEVEREIRO MARCO ABRIL MAIO JUNHO JULHO AGOSTO SETEMBRO OUTUBRO NOVEMBRO DEZEMBRO'.split()
CLOSING = re.compile(r"(?m)^[A-Z][A-Z .'-]{1,45}(?:\s*[/–-]\s*[A-Z]{2})?,\s*"
                     r"(\d{1,2}) DE ([A-Z]+) DE (\d{4})[. ]*$")
STAMP = re.compile(r'(?m)^[ \t]*(?:DATA DE (?:ASSINATURA|EMISSAO)|EMISSAO|DATA DO DOCUMENTO)\s*:\s*(\d{2}/\d{2}/\d{4})\b')


def single_document(text, title):
    # Com anexo, título concorrente em página posterior ou leitura truncada,
    # o fecho não pode ser associado com segurança ao documento principal.
    if len(text)>=60000 or re.search(r'(?m)^#* *(?:ANEXO|APENDICE)\b', text):
        return False
    first = len(text)-len(text.lstrip())
    for match in re.finditer(r'(?m)^## PAGINA \d+[ \t]*\n\s*([^\n]{1,120})',text):
        if match.start()==first:
            continue
        line = clean(match[1])
        if not line:
            continue
        words = line.split()
        if (words[0] in ROOTS and len(words)>1 and words[1] in LINK
                and not line.startswith(key(title))):
            return False
    return True


def signature_page(page):
    # Não avançar sobre páginas com cláusulas, anexos ou nova matéria.
    if len(page)>1300 or re.search(r'\b(?:ANEXO|CLAUSULA|OBJETO|ADITIVO|PARAGRAFO|PAGAMENTO)\b',page):
        return False
    if any(len(line)>120 for line in page.splitlines()):
        return False
    return bool(re.search(r'\b(?:ASSINATURAS?|TESTEMUNHAS?|SIGNATARIOS?)\b',page)
            and re.search(r'\b(?:CPF|CNPJ|COMPRADOR|VENDEDOR|CONTRATANTE|CONTRATADO|LOCADOR|LOCATARIO)\b',page))


def document_date(text):
    dates = set(STAMP.findall(text))
    pages = text.split('## PAGINA ')
    # Recuar apenas por folhas curtas de assinaturas, sem interpretar a validade delas.
    while len(pages)>1 and signature_page(pages[-1]) and not CLOSING.search(pages[-1]):
        pages.pop()
    # Datas distintas em fechos concorrentes não devem se sobrepor.
    if any(CLOSING.search(p[-2200:]) for p in pages[:-1]):
        return ''
    tail = pages[-1][-2200:]
    for day,month,year in CLOSING.findall(tail):
        if month not in MONTHS:
            continue
        try:
            dates.add(date(int(year),MONTHS.index(month)+1,int(day)).strftime('%d/%m/%Y'))
        except ValueError:
            return ''
    return unique_date(dates)


def clean(line):
    return ' '.join(line.strip(' \t#*_').split())


def candidates(raw):
    # Capa, marca e nome da instituição podem preceder o título.
    lines = []
    for number,source in enumerate(raw[:1800].splitlines()):
        line = source.strip()
        if line.startswith('## Página '):
            if lines:
                break
            continue
        if line and not line.startswith(('### Leitura da imagem','~~~',chr(96)*3)):
            lines.append((number,line))
        if len(lines)==10:
            break
    for pos,(number,line) in enumerate(lines[:8]):
        label = clean(line)
        if not label:
            continue
        root = key(label.split(' ',1)[0])
        if len(root)>30 or (root not in ROOTS and not ACTION.fullmatch(root)):
            continue
        for _,following in lines[pos+1:pos+3]:
            if not (key(label).split()[-1] in LINK or (label.isupper() and following.isupper())):
                break
            if len(label)>90 or not clean(following) or following.startswith('#'):
                break
            next_word = key(clean(following).split()[0])
            if next_word in ROOTS and key(label).split()[-1] not in LINK:
                break
            label += ' '+clean(following)
        yield number,pos,label,line.startswith('#')


INTRO = re.compile(r'^(?:POR|EM|MEDIANTE|NA FORMA DE) (?:ESTE |ESTA )?(?:INSTRUMENTO|DOCUMENTO|TERMO)'
                   r'(?: PARTICULAR| PUBLICO| PRIVADO)? (?=D[EAO] )')
PRIVATE = {'CPF','CNPJ','RG','NOME','RUA','ENDERECO','RESIDENTE','DOMICILIADO','SENHA','CONTA','CHAVE'}


def repeated(text,word):
    """Confirmar uma segunda ocorrência sem indexar todas as palavras do documento."""
    if len(word)<3:
        return False
    start = count = 0
    while (pos:=text.find(word,start))>=0:
        start = pos+len(word)
        if pos and 'A'<=text[pos-1]<='Z':
            continue
        if start<len(text) and 'A'<=text[start]<='Z':
            continue
        count+=1
        if count==2:
            return True
    return False


def subject(tokens, text):
    """Avaliar trechos completos e retomar no próximo conector após uma lacuna."""
    rest = tokens[1:]
    intro = INTRO.match(key(' '.join(rest)))
    if intro:
        rest = rest[len(intro[0].split()):]
    parts = []
    support = 0
    gap = False
    for token in rest:
        w = key(token)
        if w in {'NAO','SEM','EXCETO'}:
            return [],0,len(tokens)
        if w in PRIVATE or not token.isalpha():
            break
        if w in LINK:
            if gap and w not in {'DE','DO','DA','DOS','DAS','PARA','SOBRE'}:
                continue
            gap = False
            if not parts or key(parts[-1]) not in LINK:
                parts.append(w.lower())
            continue
        if gap:
            continue
        if w in WORDS:
            part = WORDS[w]
        elif (ACTION.fullmatch(w) and repeated(text,w)
              and re.search(r'\b(?:O|A|PARA|DE|DA|DO) '+w+r' (?:D[AEOS]|D[AO]S|EM|PARA)\b',text)):
            part = token.lower()
        else:
            while parts and key(parts[-1]) in LINK:
                parts.pop()
            gap = True
            continue
        parts.append(part)
        support += int(repeated(text,w))
    while parts and key(parts[-1]) in LINK:
        parts.pop()
    return parts,support,len(rest)


BUILDING = re.compile(r'^(?:EDIFICIO|CONDOMINIO|RESIDENCIAL) +([A-Z ]{3,40}?)(?=,|$| - )')
UNIT = re.compile(r'\b(APARTAMENTO|APTO|SALA|CASA|LOJA|BLOCO|LOTE)\.?[ ]*(?:N[.º°O ]*)?(\d{1,5}[A-Z]?)\b')
OBJECT = re.compile(r'\b(?:SEGUINTE IMOVEL|IMOVEL OBJETO|OBJETO(?: DO (?:CONTRATO|INSTRUMENTO))?)\s*[:—-]\s*(?:O |A )?')
LABEL = {'APARTAMENTO':'Apto','APTO':'Apto'}


def property_reference(raw,text,number):
    """Só usar unidade ligada ao prédio do subtítulo na descrição do objeto."""
    subtitle = []
    lines = raw[:1800].splitlines()
    continuation = key(clean(lines[number]).split()[-1]) in LINK
    for line in lines[number+1:number+5]:
        line = clean(line)
        if not line:
            continue
        match = BUILDING.match(key(line))
        if match:
            name = line.split(' ',1)[1].split(',')[0].split(' - ')[0].strip()
            if (not 1<=len(name.split())<=5 or key(name)!=match[1]
                    or set(key(name).split()) & PRIVATE):
                return ''
            subtitle.append(name)
        elif (not continuation and not line.isupper()) or ':' in line or len(line)>90:
            break
        continuation = key(line.split()[-1]) in LINK
    if len(subtitle)!=1:
        return ''
    name = subtitle[0]
    text = ' '.join(text.split())
    objects = set()
    for marker in OBJECT.finditer(text):
        clause = text[marker.end():marker.end()+250]
        unit = UNIT.match(clause)
        if not unit:
            continue
        # A unidade tem de pertencer explicitamente ao prédio, sem endereço intermediário.
        relation = re.match(r'(?: \([^()]{1,60}\))? D[OA] (?:EDIFICIO|CONDOMINIO|RESIDENCIAL) '
                            +re.escape(key(name))+r'(?=[,.;]|$)',clause[unit.end():])
        if not relation or len(UNIT.findall(clause))>1:
            return ''
        objects.add((LABEL.get(unit[1],unit[1].capitalize()),unit[2]))
    if len(objects)!=1:
        return ''
    label,number = objects.pop()
    display = ' '.join(w.lower() if key(w) in LINK else w.capitalize() for w in name.split())
    return f'{display} - {label} {number}'


LABELED = re.compile(r'(?m)^[ \t]*(?:OBJETO|PROJETO|SERVICO|PRODUTO|EQUIPAMENTO|TEMA|ASSUNTO)'
                     r'[ \t]*[:—-][ \t]*([A-Z ]{3,55})[.]?[ \t]*$')


def labeled_reference(text,title):
    """Um rótulo e outra ocorrência no corpo devem apoiar o mesmo assunto."""
    labels = {' '.join(label.split()) for label in LABELED.findall(text)}
    if len(labels)!=1:
        return ''
    value = labels.pop()
    words = value.split()
    if (not 1<=len(words)<=6 or words[0] not in WORDS or words[-1] not in WORDS
            or value in key(title) or any(w not in WORDS and w not in LINK for w in words)):
        return ''
    if not re.search(r'\b'+re.escape(value)+r'\b', LABELED.sub('',text)):
        return ''
    return ' '.join(WORDS.get(w,w.lower()) for w in words).capitalize()


def short_subject(title):
    """Preferir o objeto da expressão a cortar as últimas palavras."""
    return re.sub(r'^\S+ (?:de|da|do|das|dos|para|sobre) ', '',title).capitalize()


def compose(kind,title,reference,stamp):
    compact = re.sub(r'^(\S+) (?:particular|privado|privada|público) (?=de |da |do )',r'\1 ',title)
    subject_only = short_subject(compact)
    # Reduzir por grupos, sem cortar uma palavra ou a identificação da unidade.
    descriptive = compact
    if len(descriptive)>50:
        descriptive = subject_only
        if len(descriptive)>50:
            cuts = [m.start() for m in re.finditer(r' (?:de|da|do|das|dos|para|sobre|e|com) ',compact)
                    if len(kind)<m.start()<=50]
            descriptive = compact[:cuts[-1]] if cuts else kind
    for detail in (reference,stamp):
        if detail:
            for base in (title,compact,subject_only):
                if len(base)+3+len(detail)<=50:
                    return Titles(descriptive,base+' - '+detail)
    return Titles(descriptive,title if len(title)<=50 else descriptive)


# Uma identificação de produto requer contexto técnico e repetição fora da capa.
TECHNICAL = {'Manual','Guia','Catálogo','Ficha','Instruções','Tutorial','Caderno','Prospecto'}
MODEL = re.compile(r'(?:[A-Za-z]{3,16} )?[A-Z]{1,6}[ -]?\d{1,4}[A-Z]?')
EDITION = re.compile(r'(?m)^[ \t]*(?:DATA DE )?(?:EDICAO|PUBLICACAO|REVISAO|EMISSAO|DATA DO DOCUMENTO)'
                     r'[ :–-]+(\d{2}/\d{2}/\d{4})[ \t]*$')


def cover_titles(raw,text,number,kind,title,single):
    """Separar evidência local da capa e datas que dependem do documento inteiro."""
    lines = raw[:1800].splitlines()[number+1:]
    rows = [clean(line) for line in lines if line.strip() and not line.startswith('#')]
    if not rows:
        return None
    # Uma garantia no fim não invalida o subtítulo confirmado na abertura.
    opening = re.split(r'(?m)^## PAGINA (?![12]\b)\d+',text[:4000],1)[0]
    if not single_document(opening,title):
        return None
    model = re.sub(r'(?i)^modelo *: *','',rows[0])
    technical = (kind in TECHNICAL and MODEL.fullmatch(model)
                 and not set(key(model).replace('-',' ').split()) & PRIVATE
                 and not re.search(r'\b(?:CPF|RG|CEP|CNPJ|PIN|ID|SENHA|SERIE|PLACA)\W*\d',key(model))
                 and len(re.findall(r'(?<![\w-])'+re.escape(key(model))+r'(?![\w-])',opening))>=2)
    if technical and (re.search(r'\b[A-Z]{3}[ -]?\d{4}$',model)
                      or re.search(r'\b(?:PIN|ID|CEP|SERIE|PLACA|CLIENTE|CODIGO)\b',key(model))):
        return None
    if technical and any(MODEL.fullmatch(line) and line!=model for line in rows[1:4]):
        return None
    category = ''
    for row in (rows[1:4] if technical else rows[:1]):
        tokens = key(row).split()
        if (2<=len(tokens)<=5 and tokens[0] in WORDS and tokens[-1] in WORDS
                and tokens[0] not in ROOTS and all(t in WORDS or t in LINK for t in tokens)
                and key(row) not in key(title) and key(row) in opening
                and text.count(key(row))>=2):
            category = ' '.join(WORDS.get(t,t.lower()) for t in tokens).capitalize()
            break
    if technical and not (category or key(rows[0]).startswith('MODELO:')
                          or re.search(r'\b(?:PRODUTO|EQUIPAMENTO|MODELO|DISPOSITIVO)\b',opening)):
        return None
    if not technical and not category:
        return None
    stamp = unique_date(EDITION.findall(text)) if single else ''
    if not technical:
        return compose(kind,title,category,stamp)
    simple = kind+' - '+model
    full = title+' - '+model
    descriptive = full if len(full)<=50 else simple
    for detail in (category,stamp):
        if detail:
            for base in (descriptive,simple):
                if len(base)+3+len(detail)<=50:
                    return Titles(descriptive,base+' - '+detail)
    return Titles(descriptive,descriptive)


def public_cover(text):
    """Última opção para capas extensas. Só combina termos públicos conhecidos."""
    first = next((clean(line) for line in text[:500].splitlines()
                  if line.strip() and not line.startswith('## PAGINA ')), '')
    tokens = first.split()
    if (not 2<=len(tokens)<=7 or tokens[0] not in WORDS or tokens[-1] not in WORDS
            or tokens[0] in ROOTS or any(t not in WORDS and t not in LINK for t in tokens)
            or not single_document(text,first)):
        return '',''
    title = ' '.join(WORDS.get(t,t.lower()) for t in tokens).capitalize()
    if len(title)>50:
        return '',''
    kind = title.split()[0]
    return kind,compose(kind,title,'',unique_date(EDITION.findall(text)))


def principal(raw,text):
    options = list(candidates(raw))
    if not options:
        return None
    scores = {}
    positions = {}
    for number,pos,label,marked in options:
        # Delimitar o assunto antes de números, assinaturas e complementos soltos.
        label = re.split(r' [—–-] |[,:;()|]|\s+\d',label,1)[0]
        tokens = label.split()
        if not tokens or len(tokens)>28:
            continue
        root = key(tokens[0])
        # Um núcleo novo exige grupo nominal repetido, não apenas um nome isolado.
        if root not in ROOTS:
            if (not tokens[0].isalpha() or len(tokens)<3 or key(tokens[1]) not in LINK or key(tokens[2]) not in WORDS
                    or not ACTION.fullmatch(root) or text.count(key(' '.join(tokens[:3])))<2):
                continue
        parts,support,expected = subject(tokens,text)
        corroborated = repeated(text,root)
        if not parts and expected and not (label.isupper() and pos==0 and corroborated):
            continue
        # Uma frase em prosa não vira título por começar com substantivo conhecido.
        if len(parts)<expected and not (marked or label.isupper() or support):
            continue
        # O início e a forma de título pesam mais que repetição isolada.
        score = max(0,5-pos) + 2*marked + 2*label.isupper() + 2*bool(parts)
        score += min(2,support) + int(corroborated)
        if score<7:
            continue
        kind = WORDS.get(root,tokens[0]).capitalize()
        title = ' '.join([kind,*parts])
        if score>scores.get((kind,title),0):
            scores[kind,title] = score
            positions[kind,title] = number
    if not scores:
        return None
    ranked = sorted(scores,key=scores.get,reverse=True)
    kind,title = ranked[0]
    if len(ranked)>1 and scores[ranked[1]]==scores[ranked[0]]:
        return None
    number = positions[ranked[0]]
    reference = stamp = ''
    single = single_document(text,title)
    if kind in TECHNICAL or kind in {'Relatório','Programa','Plano','Projeto','Estudo','Cartilha','Apresentação','Boletim'}:
        cover = cover_titles(raw,text,number,kind,title,single)
        if cover:
            return Heading(number,kind,cover)
    if single:
        stamp = document_date(text)
        if not stamp and kind in TECHNICAL:
            stamp = unique_date(EDITION.findall(text))
        if 'EDIFICIO' in text or 'CONDOMINIO' in text or 'RESIDENCIAL' in text:
            reference = property_reference(raw,text,number)
        if not reference and ':' in text:
            reference = labeled_reference(text,title)
    return Heading(number,kind,compose(kind,title,reference,stamp))


# Somente a cópia usada para o nome recebe correções de layout.
PLACEHOLDER = re.compile(r'(?i)^(?:(?:insira|coloque) (?:sua? |a )?)?(?:logo(?:tipo|marca)?|brasão) aqui\b[ :–—-]*')
FORM_LABEL = re.compile(r'^(?:CODIGO|NOME|CPF|CNPJ|DATA|ASSINATURA|ENDERECO|CAMPO|CARIMBO|FOLHA|PAGINA)\b')
QUALIFIER = re.compile(r'\b(?:COM|SEM|NAO|EXCETO|EXCLUSIV[AO]S?|PROVISORI[AO]S?|DEFINITIV[AO]S?)\b')
JOIN = LINK | {'SEM','NAO','EXCETO'}
MODIFIERS = {key(w):w for w in ('exclusivo','exclusiva','provisório','provisória','definitivo','definitiva')}
SPELLING = {**WORDS,**MODIFIERS,'NAO':'não'}
SIGNAL = re.compile(r'\b(?:COM|SEM|NAO|EXCETO|EXCLUSIV[AO]S?|PROVISORI[AO]S?|DEFINITIV[AO]S?|LOGO(?:TIPO|MARCA)?)\b'
                    r'|\b(?:DE|DO|DA|DOS|DAS|PARA|SOBRE) *\r?\n|\n(?:DE|DO|DA|DOS|DAS|PARA|SOBRE) ')


def render_heading(group):
    label=' '.join(SPELLING.get(key(t),t.lower() if t.isupper() else t) for t in group)
    return label[:1].upper()+label[1:]


def alternative(raw, top, main):
    """Reconstruir a abertura apenas quando há sinais de quebra ou perda de sentido."""
    if not SIGNAL.search(top[:750]):
        return main
    lines = []
    for source in raw[:1200].splitlines():
        if source.startswith('## Página ') and lines:
            break
        row = clean(PLACEHOLDER.sub('',clean(source)))
        if not row or source.startswith(('## Página ','### Leitura da imagem','~~~','```')):
            continue
        if not lines and FORM_LABEL.match(key(row)):
            continue
        lines.append(row)
        if len(lines)==6:
            break
    for pos,row in enumerate(lines[:4]):
        parts = key(row).split()
        if not parts or universal.NOISE.match(row) or (main and parts[0]!=key(main.kind)):
            continue
        if parts[0] not in ROOTS and (len(parts)<2 or parts[1] not in JOIN):
            continue
        merged = row
        for following in lines[pos+1:pos+4]:
            tail = key(merged).split()[-1]
            first = key(following.split()[0])
            if FORM_LABEL.match(key(following)) or ':' in following or following.endswith('.'):
                break
            if tail not in JOIN and first not in JOIN and first not in MODIFIERS:
                break
            if first in ROOTS and tail not in JOIN:
                break
            merged += ' '+following
        if merged==row and not QUALIFIER.search(key(row)):
            continue
        if not re.fullmatch(r"[\wÀ-ÿ '’-]{4,100}",merged) or '_' in merged:
            continue
        tokens = merged.split()
        words = [key(t) for t in tokens]
        if len(tokens)<2 or len(tokens)>14 or words[0] in JOIN:
            continue
        cut = next((j for j,w in enumerate(words) if w in MODIFIERS or w in {'SEM','COM','NAO','EXCETO'}),len(words))
        # Conservar a negação junto ao termo seguinte, sem concatenar títulos vizinhos.
        if cut<len(words) and words[cut] in JOIN:
            if cut+1==len(words):
                tokens=tokens[:cut]
            elif cut+2<len(words) and words[cut+2] in {'DO','DA','DOS','DAS'}:
                tokens=tokens[:cut+2]
        if not tokens or key(tokens[-1]) in JOIN or any(word in PRIVATE for word in words):
            continue
        # Apresentar a abertura remontada ao classificador geral sem reler o arquivo.
        detail=render_heading(tokens)
        candidate,reading=universal.classify('# '+detail)
        if not candidate or not tokens[0].isalpha() or universal.DEVICE.match(tokens[0]):
            continue
        detail=reading.detailed
        base=render_heading(tokens[:cut]) if cut>=2 and words[cut-1] not in JOIN else detail
        if len(detail)>50 or len(base)>50:
            continue
        kind=WORDS.get(words[0],tokens[0]).capitalize()
        if main:
            previous=key(main.titles.detailed)
            # Um título íntegro com referência ou data vence a expansão sem evidência nova.
            lost = any(q not in previous.split() for q in QUALIFIER.findall(key(detail)))
            prior = previous.split()
            redundant = any(a.rstrip('S')==b.rstrip('S') for a,b in zip(prior,prior[1:]))
            # O par com/sem precisa da mesma base, inclusive em títulos de linha única.
            shared = previous==key(detail) and detail.startswith(base+' com ')
            if not (shared or lost or redundant or prior[-1] in JOIN
                    or key(detail).startswith(previous+' ')):
                continue
        return Heading(0,kind,Titles(base,detail))
    return main
