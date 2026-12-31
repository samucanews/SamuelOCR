"""Reconhecimento local do índice cadastral. Sem cálculo de DV ou consulta à PBH."""
from collections import defaultdict
import re
from quality import norm

LABEL = re.compile(r'\b(?:INDICE\s*(?:CADASTRAL|D[EO] IPTU)|INSCRICAO (?:IMOBILIARIA|CADASTRAL)|CADASTRO IMOBILIARIO)\b')
CITY = re.compile(r'\b(?:PREFEITURA(?: MUNICIPAL)? DE|MUNICIPIO DO IMOVEL|CIDADE DO IMOVEL|MUNICIPIO|IMOVEL (?:SITUADO|LOCALIZADO) EM)\s*[:=-]?\s*(BELO HORIZONTE|BH|SABARA|CONTAGEM|NOVA LIMA)\b')
BH = re.compile(r'\bPBH\b|\bIPTU\s*[-–/]?\s*(?:BH|BELO HORIZONTE)\b|\bBELO HORIZONTE\s*[-–/]?\s*IPTU\b')
UNIT = re.compile(r'\b(?:APARTAMENTO|APTO|VAGA(?: DE GARAGEM)?|LOJA|SALA|CASA|UNIDADE)\.?\s*(?:N[º°.]?\s*)?[0-9]{1,5}[A-Z]?\b')
# As duas posições opcionais são sufixos. Não completar com zeros.
D = '[0-9OISBGT]'
SEP = r'[ \t.\-]{0,4}'
INDEX = re.compile(r'(?<![\w/])('+D+'{3})'+SEP+'('+D+'{3})([A-Z]?)'+SEP+
                   '('+D+'{3})([A-Z]?)'+SEP+'('+D+'{3})'+SEP+r'([0-9XOISBGT])(?![\w/])')
PAIRS = ('O0','I1','S5','B8','G6','T7')
DETAIL = re.compile(r'<details>\s*<summary>(.*?)</summary>(.*?)</details>', re.S)


_HEADER = re.compile(r'^(?:PREFEITURA(?: MUNICIPAL)?|MUNICIPIO)\b')
_STOP = re.compile(r'\b(?:CONTRIBUINTE|CPF|CEP|ENDERECO|RUA|AVENIDA|BAIRRO|PROPRIETARIO|DESTINATARIO|NASCIMENTO|NATURALIDADE|RESIDENCIA|DOMICILIO|NOME|LOGRADOURO|RESPONSAVEL)\b')
_FISCAL = re.compile(r'^(?:RECEITA MUNICIPAL|IPTU|ISSQN|ITBI|SECRETARIA|FAZENDA MUNICIPAL|ARRECADACAO MUNICIPAL)\b')
_GUIDE = re.compile(r'^(?:DRAM|DAM|DUAM|DAMM|DAE|DUA|GUIA)\b[ –—|:-]*')


def issuer(text):
    """Examina só o timbre da leitura principal, antes dos dados pessoais."""
    lines = []
    for line in DETAIL.sub('',text).splitlines():
        line = ' '.join(line.strip(' #*\t|').split())
        if not line:
            continue
        if len(lines)>=10 or _STOP.search(norm(line)):
            break
        lines.append(line)
    fiscal = any(_FISCAL.match(norm(row)) or LABEL.search(norm(row)) for row in lines)
    cities = {}
    for i,line in enumerate(lines):
        match = _HEADER.match(norm(line))
        if not match or (match[0]=="MUNICIPIO" and not fiscal):
            continue
        explicit = False
        for j in range(i,min(i+4,len(lines))):
            name = (line[match.end():] if j==i else lines[j]).strip(' –—|:-')
            guide = _GUIDE.match(norm(name))
            if guide:
                name = name[guide.end():]
            prefix = re.match(r'^(?:DE|DA|DO|DAS|DOS)\b\s*',norm(name))
            if prefix:
                explicit = True
                name = name[prefix.end():]
            if not name:
                continue
            name = re.sub(r'\s*[-/–]\s*[A-Za-z]{2}$','',name).strip()
            key = norm(name)
            adjacent = j+1<len(lines) and (_FISCAL.match(norm(lines[j+1])) or LABEL.search(norm(lines[j+1])))
            if (not explicit and not adjacent) or _FISCAL.match(key) or LABEL.search(key):
                break
            if re.fullmatch(r"[A-Z][A-Z' -]{1,64}",key) and not re.search(
                    r'\b(?:MUNICIPAL|PREFEITURA|MUNICIPIO|GUIA|DOCUMENTO|IMOVEL|ESTADO|CNPJ|CADASTRO|PAGAMENTO|VENCIMENTO|ARRECADACAO|RECEITA|EXERCICIO|VALOR|IPTU|SECRETARIA|DO$|DA$|DE$)\b',key):
                display = ' '.join(w.lower() if norm(w) in ('DE','DO','DA','DOS','DAS') else w.title()
                                   for w in name.split())
                cities[key] = 'Belo Horizonte' if key=='BH' else display
            break
    return next(iter(cities.values())) if len(cities)==1 else ''


def municipality(text):
    cities = set('BELO HORIZONTE' if c=='BH' else c for c in CITY.findall(text))
    if len(cities)>1:
        return 'INCERTO'
    if cities:
        return cities.pop()
    return 'BELO HORIZONTE' if BH.search(text) else 'INCERTO'


def extract(text, city):
    # Em guias de Sabará o valor pode sair em outra linha, distante do rótulo.
    if city=='SABARA' and LABEL.search(norm(text)):
        for token in re.findall(r'(?<!\w)[0-9]{2}\.[0-9]{4}\.[0-9]{4}-[0-9]{3}(?!\w)', text):
            yield token, None, city, '', ''
    prev = ''
    municipal_context = re.search(r'IPTU|PBH|INDICE|CADASTRO IMOBILIARIO',norm(text))
    for line in text.splitlines():
        if not line.strip():
            continue
        t = norm(line)
        label = LABEL.search(t)
        context = t if label else prev
        local = municipality(t)
        where = city if local=='INCERTO' else local
        tagged = LABEL.search(context)
        unit = UNIT.search(context)
        found = False
        if where not in ('INCERTO','BELO HORIZONTE'):
            if tagged:
                value = re.match(r'[ \t:|#-]*(?:N[º°.]?\s*)?([0-9][0-9A-Z./-]{5,29})(?!\w)',context[tagged.end():] if label else t)
                if value:
                    found=True
                    yield value[1], None, where, '', ''
        else:
            for match in INDEX.finditer(line.upper()):
                raw = match[0]
                if sum(c.isdigit() for c in raw)<(11 if tagged else 12):
                    continue
                before = t[:match.start()]
                if re.search(r'(?:CNPJ|CPF|PROTOCOLO|TELEFONE|CODIGO DE BARRAS)\s*[:.-]?\s*$',before):
                    continue
                if not tagged and raw.isdigit() and len(raw)==14:
                    continue
                if not tagged and (where!='BELO HORIZONTE' or
                                   not (re.search(r'[ .-]',raw) or len(raw)==15 or raw.endswith('X'))):
                    continue
                if not tagged and not municipal_context:
                    continue
                a,b,c,d,e,f,g = match.groups()
                fields = (a,b+c,d+e,f,g)
                bad = ''.join(x for x in a+b+d+f+g.rstrip('X') if not x.isdigit())
                found = True
                yield raw, fields, where, bad, unit[0] if unit and len(UNIT.findall(context))==1 and len(list(INDEX.finditer(t)))==1 else ''
            if label and not found:
                tail=t[label.end():].strip(' :|#-')
                if re.fullmatch(r'[0-9][0-9A-Z .-]{6,21}',tail):
                    yield tail,None,where,'',''
        prev = t if label and not found else ''


def report(raw):
    rows=[]
    seen=defaultdict(set)
    for i,page in enumerate(re.split(r'(?m)^## Página [0-9]+[ \t]*$',raw)):
        if not page.strip():
            continue
        main=DETAIL.sub('',page)
        emitter=issuer(main)
        city=municipality(norm(main))
        if emitter:
            rows.append(f'- Página {i or 1} · Município emissor — {emitter}')
            # A cidade do contribuinte não define o formato do índice.
            property_cities = re.findall(
                r'\b(?:MUNICIPIO DO IMOVEL|CIDADE DO IMOVEL|IMOVEL (?:SITUADO|LOCALIZADO) EM)'
                r'\s*[:=-]?\s*([A-Z][A-Z -]*)',norm(main))
            city=norm(emitter)
            if any(place.strip() not in (city, 'BH' if city=='BELO HORIZONTE' else city)
                   for place in property_cities):
                city='INCERTO'
                rows.append('  - Confira o município indicado para o imóvel e o emissor da guia.')
        groups=defaultdict(list)
        readings=[('principal',main)]
        for title,body in DETAIL.findall(page):
            source=next((name for name in ('Tesseract','Apple Vision','RapidOCR') if name in title),'alternativa')
            readings.append((source,body))
        for source,body in readings:
            for original,parts,where,bad,unit in extract(body,city):
                key=(''.join(parts) if parts else original,where,unit)
                record=(source,original,parts,bad)
                if record not in groups[key]:
                    groups[key].append(record)
        for (value,where,unit),items in groups.items():
            source,original,parts,bad=items[0]
            location='Município não confirmado' if where=='INCERTO' else ('Sabará' if where=='SABARA' else where.title())
            if emitter and where==norm(emitter):
                location=emitter
            rows.append(f'- Página {i or 1} · {location}'+(' · '+unit if unit else '')+f' · `{original}`')
            if not parts:
                rows.append('  - Confira o índice no original. Sem decomposição pelo padrão de BH.')
                continue
            seen[(value,where)].add(i or 1)
            if bad:
                rows.append('  - Leitura incerta em posição numérica. Conferir '+', '.join(
                    a+' ou '+b for a,b in PAIRS if a in bad)+'.')
            else:
                rows.append('  - '+('Possível padrão de BH' if where=='INCERTO' else 'Estrutura compatível com BH')+
                            '. Zona {}, quarteirão {}, lote {}, inscrição {}, DV {}.'.format(*parts))
                rows.append(f'  - Para copiar após conferência — `{value}`')
            sources=list(dict.fromkeys(x[0] for x in items))
            if 'principal' not in sources:
                rows.append('  - Somente em leitura complementar. Confira no original.')
            if len(sources)>1:
                rows.append('  - Coincidência entre leituras — '+', '.join(sources)+'.')
            if source=='principal' and len(groups)<=60:
                for (other,other_city,other_unit),alts in groups.items():
                    if other_city!=where or (unit and other_unit and unit!=other_unit) or len(value)!=len(other):
                        continue
                    if any(x[0]=='principal' for x in alts):
                        continue
                    diff=[(j,a,b) for j,(a,b) in enumerate(zip(value,other),1) if a!=b]
                    if len(diff)==1:
                        j,a,b=diff[0]
                        rows.append(f'  - Possível divergência com a leitura {alts[0][0]} `{other}` na posição {j} do código compacto ({a} ou {b}). Confira no original.')
    if not rows:
        return ''
    for (code,where),pages in seen.items():
        if len(pages)>1:
            rows.append(f'- Índice `{code}` repetido nas páginas '+', '.join(map(str,sorted(pages)))+'.')
    return ('## Conferência de índice cadastral\n\n'+'\n'.join(rows)+
            '\n\n> Conferência local de formato. DV não calculado e cadastro municipal não consultado. '
            'Mantenha imóveis distintos separados. Confirme o município, a unidade e qualquer divergência no original antes de usar o índice.\n\n')
