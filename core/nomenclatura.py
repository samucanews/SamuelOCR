"""Sugestões locais a partir do Markdown, sem ler novamente o documento."""
from datetime import datetime
from pathlib import Path
import os
import cnm
import matricula
import titulos_conteudo
import cabecalhos
import universal
import guias_iptu
import energia
import re
import shutil
import subprocess
import sys
import unicodedata

LEVELS = {
    'discreto': 'Discreto — tipo ou assunto principal',
    'descritivo': 'Descritivo — inclui a identificação principal',
    'detalhado': 'Detalhado — inclui mais dados, como datas ou locais',
    'original': 'Manter nome de origem se seguro',
}
DOC_LIMIT = 400000
MIXED = 'Escritura e Matrícula'
SHEETS = ('Matrícula', MIXED)
PERSONAL = {'CNH', 'CPF', 'RG', 'Nascimento', 'Casamento'}
LIMIT = 50


NON_ASCII = re.compile(r'[^\x00-\x7f]')


def norm(s):
    # ASCII não contém marcas combinantes. Examinar só as demais letras e sinais.
    text=unicodedata.normalize('NFD',s.upper())
    if text.isascii():
        return text
    return NON_ASCII.sub(lambda m: '' if unicodedata.combining(m[0]) else m[0],text)


def notarial(text,original):
    """O ato precisa de contexto notarial na leitura principal."""
    if 'ESCRITURA' not in text or not re.search(r'(?m)^\s*CERTIDAO\b',text[:1200]):
        return
    if 'LIVRO' not in text or '## PAGINA 2' in text:
        return
    readings=norm(original[:24000])
    acts={'DOACAO':'Doação','COMPRA E VENDA':'Compra e Venda','PERMUTA':'Permuta',
          'INVENTARIO':'Inventário','PARTILHA':'Partilha','CESSAO':'Cessão'}
    found=set(re.findall(r'(?m)^ *ESCRITURA (?:PUBLICA )?DE ('+'|'.join(acts)+r')\b',readings))
    title='Certidão de Escritura'
    if len(found)==1:
        act=found.pop()
        if act in text:
            title+=' de '+acts[act]
            if 'RESERVA DE USUFRUTO' in text and 'COM RESERVA DE USUFRUTO' in readings:
                title+=' com Reserva de Usufruto'
    detailed=title
    title=title.split(' com Reserva')[0]
    for label,pattern in [('Livro',r'LIVRO'),('Folha',r'FOLHAS?')]:
        values=set(re.findall(r'(?m)^ *'+pattern+r' *: *(\d{1,6}(?:-[A-Z])?)\b',readings))
        if len(values)==1:
            detailed+=' - '+label+' '+values.pop()
    return 'Certidão de Escritura',titulos_conteudo.Titles(title,detailed)


class AlternativeSheet(titulos_conteudo.Titles):
    """A prévia mantém a ressalva da conferência do CNM."""


def alternate_sheet(head,raw,original):
    section=head.partition('## Código Nacional de Matrícula (CNM)')[2].split('\n## ')[0]
    if not section or re.search('diverg|incompat|distintos',section,re.I):
        return
    matches=re.findall(r'Página (\d+) — Matrícula ([\d.]+) no cabeçalho e (\d{7}) no CNM\. Leitura alternativa [^\n]*? compatível\.',section)
    if len(matches)!=1:
        return
    page,value,digits=matches[0]
    codes={re.sub(r'\D','',m[0]) for m in cnm.CODE.finditer(original)}
    if len(codes)!=1 or not value.replace('.','').isdigit():
        return
    code=codes.pop()
    if code[6:14]!='2'+digits or cnm.dv(code[:14])!=code[-2:] or int(value.replace('.',''))!=int(digits):
        return
    def page_text(s):
        return s.partition('## Página '+page+'\n')[2].split('## Página ')[0]
    main=page_text(raw)
    if not cnm.CODE.search(main) or matricula.HEADER.search(raw):
        return
    title='Matrícula '+value
    detailed=title
    # Apenas descrição do bem na própria ficha, com confirmação em outra leitura.
    pattern=re.compile(r'(?im)^\s*(?:Casa|Barracão|Prédio|Imóvel)\s+n[º°.o]*\s*(\d{1,3}[.,]\d{3}|\d{1,6})\s+(?:da|à|na)\s+((?:rua|avenida|travessa|praça) [^\d,;\n]{2,50})[,;]')
    def locations(s):
        return {(street.strip(),re.sub(r'\D','',num)) for num,street in pattern.findall(s)}
    candidates=locations(main)
    if len(candidates)==1:
        street,num=candidates.pop()
        alternatives=re.findall(r'<details\b[^>]*>(.*?)</details>',page_text(original),re.S|re.I)
        if any((street,num) in locations(a) for a in alternatives):
            detailed+=' - '+street[0].upper()+street[1:]+', '+num
            districts=set(re.findall(r'(?im)^BAIRRO +([^\d\n,]{3,36})$',main))
            if len(districts)==1:
                district=districts.pop().strip()
                if any('BAIRRO '+district in ' '.join(a.split()) for a in alternatives):
                    detailed+=' - '+district
    return AlternativeSheet(title,detailed)


def classify(doc):
    head, marker, raw = doc.partition('## Transcrição bruta (auditoria)')
    if not marker:
        head, raw = '', doc
    raw, _, summary = raw.partition('## Resumo auxiliar para conferência')
    original=raw[:200000]
    raw = re.sub(r'<details\b[^>]*>.*?(?:</details>|\Z)', '',original,flags=re.I|re.S)[:60000]
    raw = raw.split('### Outra folha')[0].split('### Origem incerta')[0]
    text = norm(raw)
    top = text[:1300]
    mixed = '### Outra folha' in original or '### Origem incerta' in original
    if not mixed and len(original)<200000 and len(raw)<60000:
        bills=energia.read(text)
        if bills:
            return energia.KIND,bills
    main = None if mixed else cabecalhos.principal(raw,text)
    kinds = set()
    for regex, kind in (
        (r'CARTEIRA NACIONAL DE HABILITACAO|^CNH\b','CNH'),
        (r'CARTEIRA DE IDENTIDADE|^RG$','RG'),
        (r'CADASTRO DE PESSOAS FISICAS|^CPF$','CPF'),
        (r'CERTIDAO DE NASCIMENTO','Nascimento'),
        (r'CERTIDAO DE CASAMENTO','Casamento'),
        (r'CERTIFICADO DE REGISTRO E LICENCIAMENTO','CRLV'),
        (r'CERTIFICADO DE REGISTRO DE VEICULO','CRV'),
        (r'AUTORIZACAO PARA TRANSFERENCIA DE PROPRIEDADE DE VEICULO','ATPV'),
        (r'ESCRITURA PUBLICA','Escritura'),
        (r'\b(?:IPTU|IMPOSTO (?:SOBRE A PROPRIEDADE )?PREDIAL E TERRITORIAL URBANO)\b','IPTU'),
        (r'(?:CONTA|FATURA) DE (?:ENERGIA|LUZ)','Energia'),
        (r'(?:CONTA|FATURA) DE AGUA','Conta de água'),
    ):
        for match in re.finditer(regex,top,re.M):
            start = top.rfind('\n',0,match.start())+1
            prefix = top[start:match.start()].strip(' #*\t')
            if prefix and (main or kind in PERSONAL):
                continue
            if main and top.count('\n',0,start)>main.line:
                continue
            kinds.add(kind)
            break
    if not mixed and kinds <= {'Escritura','CPF','RG'}:
        certificate=notarial(text,original)
        if certificate:
            return certificate
    if not kinds and (not main or main.kind=='Protocolo') and 'PROTOCOLO DEPOSITO' in top and 'CAIXA ELETRONICO' in text:
        return ('Protocolos de depósito' if '### PROTOCOLO A DIREITA' in text else 'Protocolo de depósito'),raw
    if not mixed and not kinds:
        main = cabecalhos.alternative(raw,top,main)
    if main and not kinds:
        # Estrutura observável é mais informativa para listas e tabelas.
        structured = titulos_conteudo.classify(text)
        if structured[0] in ('Lista','Tabela','Comprovante bancário','Apostas'):
            return structured
        if main.kind=='Contrato':
            return universal.enrich(main.kind,main.titles,raw)
        return main.kind,main.titles
    conflict='Cabeçalhos divergentes' in head or 'números de matrícula diferentes' in head
    if 'Escritura' in kinds and kinds <= {'Escritura','RG','CPF'}:
        sheet=matricula.attached_sheet(raw)
        if sheet is not None:
            return MIXED,'' if conflict else sheet
    if kinds=={'IPTU'} and matricula.HEADER.search(raw) and matricula.PROPERTY.search(raw):
        kinds.clear()
    if not kinds and matricula.is_sheet(raw):
        kinds.add('Matrícula')
    if '## CNH — resumo' in summary:
        kinds.add('CNH')
    for kind in re.findall(r'Modelo provável — (CRLV-e|CRLV|CRV|Recibo de transferência de veículo)\b',head):
        kinds.add({'Recibo de transferência de veículo':'ATPV','CRLV-e':'CRLV'}.get(kind,kind))
    if len(kinds)>1:
        return '', ''
    if kinds:
        kind=kinds.pop()
        if kind=='CRLV' and re.search(r'\bCRLV-E\b',top):
            kind='CRLV-e'
        fields=raw
        if kind=='Matrícula':
            if conflict:
                return kind,''
            fields=matricula.title_fields(matricula.corroborate(raw,original))
            if not mixed and 'Leitura alternativa' in head and not matricula.number(fields):
                fields=alternate_sheet(head,raw,original) or fields
            return kind,fields
        if kind=='IPTU':
            return kind,guias_iptu.read(raw,head,text) if not mixed else ''
        if kind=='CNH' and '## CNH — resumo' in summary:
            fields+='\n'+re.sub(r'(?m)^- \*\*(Nome|Emissão)\*\* ',r'\1: ',summary.split('\n---')[0])
        if ('Nome para conferência' in summary or 'divergentes' in summary.lower()
                or len(re.findall(r'(?m)^## Página ',raw))>1):
            fields=''
        return kind,fields
    if 'EMOLUMENTOS' in text and ('TAXAS' in text or 'FISCAL' in text):
        return 'Emolumentos e taxas',''
    if '## LISTAS POR POSICAO' in text:
        return ('Lista de presença' if re.search(r'\bDATE\b',text) and re.search(r'\bNAME\b',text)
                else 'Lista em colunas'),''
    if '## Conferência de somatórios' in summary:
        return 'Lista de valores',''
    if len(text)<1800 and re.search(r'\b(?:FELI[ZS] NATA[L1]|MERRY CHR[I1]STMAS{1,2})\b',text):
        personal=re.search(r'\b(?:TE AMO|COM CARINHO|BEIJOS?|QUERID[OA]|ABRACOS?|WITH LOVE)\b',text)
        signed=re.search(r'(?m)^[A-Z]{3,20}$',text)
        return ('Bilhete de Natal' if personal and signed else 'Mensagem de Natal'),''
    if re.search(r'(?m)^(?:MY (?:DEAR|REAR)|DEAR|QUERID[AO]|PREZAD[AO]) ',top) and re.search(
            r'(?m)(?:\bYOUR?S (?:IN|TRULY|SINCERELY)|ATENCIOSAMENTE|COM CARINHO|ABRACOS)',text):
        return 'Carta',''
    if mixed:
        return '',''
    result = titulos_conteudo.classify(text)
    if not result[0] and text.count('## PAGINA ')>1:
        result = cabecalhos.public_cover(text)
    if not result[0]:
        return universal.classify(raw)
    if result[0].startswith('Comprovante') and isinstance(result[1],titulos_conteudo.Titles):
        return universal.enrich(result[0],result[1],raw)
    return result


def content_title(stage):
    with stage.open(encoding='utf8') as stream:
        _,fields=classify(stream.read(DOC_LIMIT))
    return (isinstance(fields,(titulos_conteudo.Titles,energia.Bundle)) or
            isinstance(fields,guias_iptu.Guide) and bool(fields.index))


def field(text,label):
    values = re.findall(r'(?im)^[ \t]*(?:'+label+r')[ \t]*(?:[:—]|$)\s*([^\n]{1,100})$',text)
    distinct = {v.strip() for v in values}
    return distinct.pop() if len(distinct)==1 else ''


def words(value,minimum=2):
    if (minimum<=len(value.split())<=8 and re.fullmatch(r"[A-Za-zÀ-ÖØ-öø-ÿ '-]+",value)
            and not re.search(r'\b(?:CPF|RG|RUA|AVENIDA|ENDERECO|FILIACAO|PAI|MAE|NOME|ILEGIVEL|CONFERIR|REGISTRO|BAIRRO|CEP|CHASSI|RENAVAM|NASCIMENTO|TITULAR)\b',norm(value))):
        return value.title()
    return ''


def date_detail(text,label,fmt,output):
    value=field(text,label)
    try:
        return datetime.strptime(value,fmt).strftime(output)
    except ValueError:
        return ''


def describe(kind,text,level):
    if isinstance(text,energia.Bundle):
        return text.title(level)
    if level=='discreto' or not text:
        return kind
    if isinstance(text,titulos_conteudo.Titles):
        return text.detailed if level=='detalhado' else text.descriptive
    name=detail=''
    if kind in PERSONAL:
        if kind=='Casamento':
            a,b=[words(field(text,'Cônjuge '+n)) for n in ('1','2')]
            if a and b:
                name=a+' e '+b
        else:
            label='Registrad[oa]|Nome do registrad[oa]' if kind=='Nascimento' else 'Nome(?: completo| do titular)?|Titular'
            name=words(field(text,label))
        detail=date_detail(text,'(?:Data de )?Emissão','%d/%m/%Y','%Y-%m-%d')
        if kind=='CNH':
            validity=date_detail(text,'(?:Data de )?Validade','%d/%m/%Y','%Y-%m-%d')
            if validity:
                detail='Validade '+validity
        face=field(text,'Face|Lado').title()
        if not detail and face in ('Frente','Verso'):
            detail=face
    elif kind in ('Energia','Conta de água'):
        name=date_detail(text,'Competência|Referência','%m/%Y','%Y-%m')
        detail=words(field(text,'Concessionária'),1)
    elif kind=='IPTU':
        return text.title(level) if isinstance(text,guias_iptu.Guide) else guias_iptu.read(text).title(level)
    elif kind in ('CRLV','CRLV-e'):
        model=field(text,'(?:Marca/)?Modelo')
        if re.fullmatch(r'[A-Za-z][A-Za-z /.-]{1,35}',model):
            name=words(model.replace('/',' '),1)
        detail=date_detail(text,'Exercício','%Y','%Y')
    elif kind in SHEETS:
        return matricula.title(text,level,kind)
    elif kind=='Escritura':
        if 'COMPRA E VENDA' in norm(text[:300]):
            name='Compra e venda'
        detail=date_detail(text,'Data do ato','%d/%m/%Y','%Y-%m-%d')
    title=kind
    if name:
        title+=' - '+name
    if level=='detalhado' and detail and len(title)+len(detail)+3<=LIMIT:
        title+=' - '+detail
    return title


def fallback(stem,original=False):
    # Sem evidência de assunto, aceitar identificadores de câmera e títulos simples.
    if re.fullmatch(r'(?i)(?:IMG|DSC|PXL|SCAN|FOTO)[_-]?\d{1,6}',stem):
        return stem
    if not original and not re.fullmatch(r'(?i)(?:arquivo|imagem|documento|foto|scan|teste|amostra|rascunho|anexo|texto|sem titulo|desconhecido|ambíguo|relatório|notas|cópia|recibo)(?:[ _-]\d{1,3})?',stem):
        return 'Documento'
    if re.fullmatch(r'(?i)(?:arquivo|imagem|documento|foto|scan|teste|amostra|anexo)[ _-]\d{1,3}',stem):
        return stem
    if (re.fullmatch(r'[^\W\d_]+(?:[ _-][^\W\d_]+)*',stem)
            and not re.search(r'\b(?:CON|PRN|AUX|NUL|RUA|AVENIDA|CPF|RG|CEP|CHASSI|RENAVAM|CNH|PLACA|SENHA)\b',norm(stem.replace('_',' ')))):
        return stem
    return 'Documento'


FORMATS = {
    'Imagem': 'png jpg jpeg bmp tif tiff webp heic heif',
    'Planilha': 'xls xlsx ods csv tsv',
    'Apresentação': 'ppt pptx odp',
    'Texto': 'txt rtf md markdown doc docx odt',
    'Documento PDF': 'pdf',
    'Arquivo compactado': 'zip',
    'Mensagem': 'msg eml',
    'Página web': 'html htm',
}
FORMAT_NAMES={'.'+ext:kind for kind,extensions in FORMATS.items() for ext in extensions.split()}


def suggest(i,source,level,kind,fields):
    title=describe(kind,fields,level) if kind else fallback(source.stem,level=='original')
    if title=='Documento' and level!='original':
        ext=source.suffix.lower()
        title=FORMAT_NAMES.get(ext,title)
        if title=='Imagem' and re.match(r'^(?:CAPTURA DE TELA|SCREENSHOT|CLEANSHOT)[ _-]',norm(source.stem)):
            title='Captura de tela'
        if level!='discreto' and ext in FORMAT_NAMES and ext!='.pdf':
            title+=' '+ext[1:].upper()
        return f'{title} - {i:03d}'
    if title=='Documento' or (kind in PERSONAL and title==kind):
        title+=f' - {i:03d}'
    return title


def title_limit(kind,level):
    return matricula.LIMIT if kind in (*SHEETS,'IPTU','Certidão de Escritura',energia.KIND) and level=='detalhado' else LIMIT


def fit(title,limit,number,office=''):
    suffix='' if number==1 else f' ({number})'
    if office and number>1:
        suffix=' - '+office+('' if number==2 else f' ({number-1})')
    if limit>LIMIT:
        while len(title)+len(suffix)>limit and ' - ' in title:
            title=title.rsplit(' - ',1)[0]
    if suffix and len(title)+len(suffix)>limit:
        # Uma colisão não pode mudar o número da unidade ou a data de fecho.
        parts=title.split(' - ')
        if re.fullmatch(r'(?:Apto|Sala|Casa|Loja|Bloco|Lote) [0-9]+[A-Z]?',parts[-1]) and len(parts)>=3:
            title=parts[0]+' - '+parts[-1]
        elif len(parts)>1 and re.fullmatch(r'\d{4}-\d{2}-\d{2}',parts[-1]):
            title=' - '.join(parts[:-1])
    return title[:limit-len(suffix)].rstrip(' .-')+suffix


def warning(kind,level,title):
    if kind=='IPTU' and level in ('descritivo','detalhado') and (title=='IPTU' or title.startswith('IPTU - ')):
        return ' (inscrição ausente ou divergente)'
    if kind=='IPTU' and level=='detalhado' and not matricula.AFTER.search(title):
        return ' (endereço do imóvel sem confirmação)'
    if kind in SHEETS and level in ('descritivo','detalhado'):
        if title==kind:
            return ' (número ausente ou divergente)'
        if level=='detalhado' and ' - ' not in title:
            return ' (endereço ou lote sem confirmação)'
    return ''


class Targets(list):
    """Destinos individuais e nome do consolidado aprovado na mesma prévia."""
    report_name = '00 - Markdown Inteligente.md'
    folder_subject = ''
    folder_stamp = None
    folder_attempt = 1


def batch_folder(base,targets=None,*,create=False,organized=False):
    """Prévia sem gravação. Reservar a pasta só após a aprovação do lote."""
    prefix='Arquivos organizados' if organized else 'Markdown Inteligente'
    subject=getattr(targets,'folder_subject','')
    stamp=getattr(targets,'folder_stamp',None) or datetime.now().strftime('%Y-%m-%d %Hh%M')
    attempt=getattr(targets,'folder_attempt',1)
    plain=f'{prefix} - {stamp}'
    name=f'{prefix} - {subject} - {stamp}' if subject else plain
    if organized and subject:
        name=f'{subject} - {stamp}'
    # Nunca cortar uma negação ou identificação pela metade. Em caminhos
    # extensos, dispensar o assunto antes de comprometer os arquivos internos.
    if subject:
        if os.name=='nt':
            def units(value):
                return len(value.encode('utf-16-le'))//2
            longest=max([units(targets.report_name)]+[units(p.name) for p in targets])
            if units(str(base/name))+longest+10>259:
                name=plain
        elif len(name.encode('utf8'))>240:
            name=plain
    while True:
        path=base/(name if attempt==1 else f'{name} ({attempt})')
        if create:
            try:
                path.mkdir(mode=0o700)
                return path
            except FileExistsError:
                pass
        elif not os.path.lexists(path):
            if targets is not None:
                targets.folder_stamp=stamp
                targets.folder_attempt=attempt
            return path
        attempt+=1


def collective(label):
    first,space,rest=label.partition(' ')
    plural={'Conta':'Contas','Autorização':'Autorizações','Declaração':'Declarações','Certidão':'Certidões',
            'Manual':'Manuais','Proposta':'Propostas','Relatório':'Relatórios',
            'Comprovante':'Comprovantes','Contrato':'Contratos','Matrícula':'Matrículas',
            'Bilhete':'Bilhetes','Termo':'Termos','Guia':'Guias','Lista':'Listas',
            'Comprovante bancário':'Comprovantes bancários'}
    return plural.get(label,plural.get(first,first)+space+rest)


def consolidated(items,level):
    """Só usar um assunto específico se o conjunto inteiro o sustentar."""
    count=len(items)
    kinds={kind for kind,_,_ in items}
    kind=next(iter(kinds)) if len(kinds)==1 else ''
    group=collective(kind) if kind else 'Documentos diversos'
    if 2<=len(kinds)<=4 and '' not in kinds:
        ordered=list(dict.fromkeys(k for k,_,_ in items))
        labels=[collective(k) if sum(x==k for x,_,_ in items)>1 else k for k in ordered]
        subject=', '.join(labels[:-1])+' e '+labels[-1]
        if len(subject)<=50:
            group=subject
    if level=='discreto':
        return '00 - Markdown Inteligente - '+group[:50].rstrip(' .-')+'.md'
    subjects={base for _,base,_ in items}
    if kind and len(subjects)==1:
        base=next(iter(subjects))
        group=collective(base)
        if level=='detalhado':
            variants={title[len(base)+1:] for _,_,title in items if title.startswith(base+' ')}
            if len(variants)==2 and all(title.startswith(base+' ') for _,_,title in items):
                for variant in variants:
                    if variant.startswith('com ') and 'sem '+variant[4:] in variants:
                        title=group+' - Com e sem '+variant[4:]
                        if len(title)<=80:
                            return '00 - '+title+'.md'
            details={title for _,_,title in items}
            if len(details)==1 and len(next(iter(details)))<=80:
                group=collective(next(iter(details)))
    suffix=f'{count} documentos' if kind else f'{count} arquivos'
    return '00 - '+group[:60].rstrip(' .-')+' - '+suffix+'.md'


def distinct_guides(guides):
    numbers={}
    for guide in guides:
        if guide.index and guide.number:
            numbers.setdefault(guias_iptu.compact(guide.index),set()).add(guide.number)
    return {key for key,values in numbers.items() if len(values)>1}


def group_base(kind,fields):
    if isinstance(fields,energia.Bundle):
        return fields
    return fields.descriptive if isinstance(fields,titulos_conteudo.Titles) else kind


def group_report(items,guides,level):
    if items and all(isinstance(base,energia.Bundle) for _,base,_ in items):
        bills=energia.Bundle(tuple(b for _,base,_ in items for b in base.bills))
        return '00 - '+bills.title(level,files=len(items))+'.md'
    if len(guides)==len(items) and all(g.table for g in guides):
        return guias_iptu.consolidated(guides,level)
    return consolidated(items,level)


def plan(rows,level,folder=None,*,warnings=None,guide_cache=None):
    """Linhas (ordem, origem, caminho temporário). Nenhuma gravação na prévia."""
    if level not in LEVELS:
        raise ValueError('Opção de nomenclatura inválida.')
    occupied={}
    result=Targets()
    items=[]
    prepared=[]
    guides=[]
    for i,source,stage in rows:
        kind,fields='',''
        if level!='original' and source.suffix.lower()!='.zip':
            if guide_cache is not None and stage in guide_cache:
                kind,fields=guide_cache[stage]
            else:
                with stage.open(encoding='utf8') as stream:
                    kind,fields=classify(stream.read(DOC_LIMIT))
                if guide_cache is not None and isinstance(fields,(guias_iptu.Guide,titulos_conteudo.Titles,energia.Bundle)):
                    guide_cache[stage]=(kind,fields)
        title=suggest(i,source,level,kind,fields)
        base=group_base(kind,fields)
        if isinstance(fields,guias_iptu.Guide):
            guides.append(fields)
        elif kind not in SHEETS:
            fields=None
        prepared.append((i,source,kind,fields,title,base))

    # Conhecer o lote antes de nomear a primeira via. Não reabrir os Markdown.
    distinguish=distinct_guides(guides)
    for i,source,kind,fields,title,base in prepared:
        parent=folder or source.parent
        if parent not in occupied:
            occupied[parent]={norm(p.name) for p in parent.iterdir()} if parent.exists() else set()
        used=occupied[parent]
        if isinstance(fields,guias_iptu.Guide) and guias_iptu.compact(fields.index) in distinguish:
            title=fields.title(level,distinguish=True)
        if folder and level!='original':
            items.append((kind,base,title))
        if warnings is not None:
            warnings[i]=warning(kind,level,title)
            if isinstance(fields,AlternativeSheet) and level!='discreto':
                warnings[i]+=' (cabeçalho em leitura alternativa, conferir no original)'
            if isinstance(fields,guias_iptu.Guide) and fields.issue and level!='discreto':
                warnings[i]=' ('+fields.issue+')'
        prefix=f'{i:02d} - ' if folder else ''
        n=1
        while True:
            limit=title_limit(kind,level)
            office=matricula.office(fields) if isinstance(fields,str) and kind in SHEETS and limit>LIMIT and title!=kind and n>1 else ''
            stem=fit(title,limit,n,office)
            name=prefix+stem+'.md'
            if norm(name) not in used:
                break
            n+=1
        used.add(norm(name))
        result.append(parent/name)
    if len(items)>1:
        result.report_name=group_report(items,guides,level)
    if folder and items and (len(items)>1 or rows[0][0]==0):
        report=result.report_name if len(items)>1 else result[0].name
        subject=Path(report).stem.removeprefix('00 - ').removeprefix('Markdown Inteligente - ')
        if subject!='Markdown Inteligente' and any(kind for kind,_,_ in items):
            result.folder_subject=subject
    return result


def ask(message,options,*,title='SamuelOCR · Nomes dos Markdown',edit=None):
    """Diálogo local. Apenas os títulos já filtrados entram na prévia."""
    if sys.platform=='darwin':
        # Passar os dados pela entrada padrão, fora da linha de comando.
        import json
        script = '''ObjC.import("Foundation");
const data = $.NSFileHandle.fileHandleWithStandardInput.readDataToEndOfFile;
const params = JSON.parse(ObjC.unwrap($.NSString.alloc.initWithDataEncoding(data, $.NSUTF8StringEncoding)));
const app = Application.currentApplication();
app.includeStandardAdditions = true;
function show() {
if (params[3] !== null) {
    try {
        return app.displayDialog(params[0], {withTitle:params[2], defaultAnswer:params[3],
            buttons:["Cancelar", "Usar título"],defaultButton:2,cancelButton:1}).textReturned;
    } catch (error) { if (error.errorNumber === -128) return ""; throw error; }
}
const answer = app.chooseFromList(params[1], {withTitle:params[2],
    withPrompt:params[0], defaultItems:[params[1][0]],okButtonName:"Continuar",cancelButtonName:"Cancelar"});
return answer ? answer[0] : "";
}
show();'''
        r=subprocess.run(['/usr/bin/osascript','-l','JavaScript','-e',script],
                         input=json.dumps([message,options,title,edit]),text=True,capture_output=True,check=True)
        return r.stdout.strip()
    import tkinter as tk
    from tkinter import ttk
    root=tk.Tk()
    root.title(title)
    if edit is not None:
        from tkinter.simpledialog import askstring
        root.withdraw()
        try:
            return askstring(title,message,initialvalue=edit,parent=root) or ''
        finally:
            root.destroy()
    frame=ttk.Frame(root,padding=18)
    frame.pack()
    ttk.Label(frame,text=message,wraplength=540).pack(anchor='w',pady=8)
    selected=tk.StringVar(root,value=options[0])
    for label in options:
        ttk.Radiobutton(frame,text=label,variable=selected,value=label).pack(anchor='w',pady=3)
    answer=[]
    def accept():
        answer.append(selected.get())
        root.destroy()
    ttk.Button(frame,text='Continuar',command=accept).pack(side='right',pady=10)
    ttk.Button(frame,text='Cancelar',command=root.destroy).pack(side='right',padx=10)
    root.bind('<Escape>',lambda event:root.destroy())
    root.mainloop()
    return answer[0] if answer else ''


def safe(name):
    return ''.join(c if c.isprintable() else ' ' for c in name)[:64]


def preview(rows,folder=None,*,base=None):
    if os.environ.get('SAMUELOCR_TESTE_INSTALADOR')=='1':
        return plan(rows,'original',folder)
    # As saídas temporárias permanecem imutáveis durante esta prévia.
    guide_cache={}
    while True:
        choice=ask('Como nomear os Markdown desta seleção?\nAs sugestões dependem do conteúdo reconhecido. '
                   'Os nomes podem revelar dados pessoais em pastas compartilhadas. '
                   'Confira também os nomes de origem. O conteúdo dos arquivos não será anonimizado.',
                   list(LEVELS.values()))
        level=next((k for k,v in LEVELS.items() if v==choice),None)
        if not level:
            return None
        warnings={}
        targets=plan(rows,level,folder,warnings=warnings,guide_cache=guide_cache)
        size=4 if any(len(p.name)>64 for p in targets) else 8
        for start in range(0,len(rows),size):
            end=min(start+size,len(rows))
            lines=[f'{i:02d} · {safe(src.name)} → {dst.name}{warnings[i]}' for (i,src,_),dst in
                   zip(rows[start:end],targets[start:end])]
            if folder and len(rows)>1 and start==0:
                lines.insert(0,'Consolidado → '+targets.report_name)
            if folder and start==0:
                directory=batch_folder(base or rows[0][1].parent,targets)
                lines.insert(0,'Pasta → '+directory.name)
            confirm='Gravar arquivos' if end==len(rows) else 'Próxima página'
            action=ask(f'Prévia · {start+1} a {end} de {len(rows)}\n'+'\n'.join(lines),
                       [confirm,'Mudar nomenclatura'])
            if action=='Mudar nomenclatura':
                break
            if action!=confirm:
                return None
        else:
            return targets


def publish(rows,targets):
    for (_,_,stage),target in zip(rows,targets,strict=True):
        with stage.open('rb') as src,target.open('xb') as dst:
            shutil.copyfileobj(src,dst)


def save(paths,tmp):
    rows=[(i,Path(p).absolute(),Path(tmp)/f'{i}.md') for i,p in enumerate(paths,1)]
    targets=preview(rows)
    if targets:
        publish(rows,targets)


if __name__=='__main__':
    save(sys.argv[2:],sys.argv[1])
