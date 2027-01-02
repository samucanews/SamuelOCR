"""Títulos compostos apenas com termos públicos e contagens locais."""
from datetime import datetime
import re
import unicodedata
from typing import NamedTuple


class Titles(NamedTuple):
    descriptive: str
    detailed: str


# Combinar termos simples em vez de exportar uma frase livre do OCR.
TERMS = {unicodedata.normalize('NFD',word.upper()).encode('ascii','ignore').decode():word
         for word in """agenda atividades aula aulas aviso cardápio compras comprovante
         confirmação controle cronograma curso cursos despesas entregas estoque eventos
         extrato feira férias horários ingressos inventário itens lista manutenção materiais
         mensal orçamento pagamentos pauta pedidos planejamento preços produtos programação
         projeto projetos recibo relatório reserva reservas resumo reunião reuniões roteiro
         semanal serviços tabela tarefas treinamento viagem viagens vendas oficina oficinas
         conferência calendário contrato entrega inscrição resultado resultados transporte
         visitas visita supermercado obras reforma construção refeições atendimento
         semana exercícios trabalho leitura escolar anual
         locação compra venda prestação pagamento aluguel condomínio mercadorias
         solicitação declaração proposta comercial mensalidade matrícula
         financeiro financeira custos
         produto serviço assistência técnica participação conclusão comunicação
         assembleia ata recibos boletim notas certificado fiscal eletrônica nota""".split()}
LINKS={'DE','DA','DAS','DO','DOS','E','PARA'}
BULLET=re.compile(r'^(?:[-*•▪✓]|\d{1,3}[.)])\s+\S')
DRAW_HEADER=re.compile(r'^MEGA[ -]?SENA\s+CONCURSO\s+SITUACAO DA APOSTA$')
# São seis dezenas distintas seguidas pelo concurso e pela situação da linha.
BET=re.compile(r'((?:[0-9]{2} ){6})([0-9]{3,6}) (?:EFETIVADA|ETETIVADA)\b')


def bets(lines):
    headers=[j for j,line in enumerate(lines) if DRAW_HEADER.fullmatch(' '.join(line.split()))]
    if len(headers)!=1:
        return '',''
    body=' '.join(' '.join(lines[headers[0]+1:]).split())
    pos=0
    draws=[]
    while row:=BET.match(body,pos):
        numbers=list(map(int,row[1].split()))
        if len(set(numbers))!=6 or not all(1<=v<=60 for v in numbers):
            return '',''
        draws.append(row[2])
        pos=row.end()+1
    if not draws:
        return '',''
    name='Apostas Mega-Sena'
    # Uma linha incompleta ou outro concurso impede publicar número e contagem.
    if len(set(draws))!=1 or not int(draws[0]) or re.search(r'\b\d{2} +\d{2}\b|\b\d{3,}\b|APOSTA|EFETIVADA',body[pos:]):
        return 'Apostas',Titles(name,name)
    count=len(draws)
    suffix='aposta' if count==1 else 'apostas'
    return 'Apostas',Titles(name,f'Mega-Sena - Concurso {draws[0]} - {count} {suffix}')


def heading(line):
    words=line.strip('# *:').split()
    if not 1<=len(words)<=6 or words[0] not in TERMS or words[-1] not in TERMS:
        return ''
    if any(w not in TERMS and w not in LINKS for w in words):
        return ''
    title=' '.join(TERMS.get(w,w.lower()) for w in words).capitalize()
    return title if len(title)<=50 else ''


BANKS = {
    'BRADESCO':'Bradesco', 'ITAU':'Itaú', 'BANCO DO BRASIL':'Banco do Brasil',
    'CAIXA':'Caixa', 'CAIXA ECONOMICA FEDERAL':'Caixa', 'SANTANDER':'Santander',
    'NUBANK':'Nubank', 'BANCO INTER':'Banco Inter', 'SICOOB':'Sicoob', 'SICREDI':'Sicredi',
}
BANK = '|'.join(sorted(BANKS, key=len, reverse=True))
ISSUER = re.compile(
    r'(?m)(?:^(?:BANCO (?:EMISSOR|DE ORIGEM)|INSTITUICAO DE ORIGEM)\s*[:\-]\s*'
    r'|(?:REALIZADA|EFETUADA) POR MEIO D[OA] |^EMITIDO P(?:OR|ELO) )'
    rf'(?:BANCO (?!DO BRASIL))?({BANK})(?=$|[.,| ]|\n)')
CHANNEL = re.compile(rf'(?m)^({BANK})\s+(?:INTERNET BANKING|MOBILE)\b')
RECEIPT = re.compile(r'\bCOMPROVANTE (?:DE |DA )?(?:TRANSACAO BANCARIA|TRANSFERENCIA|PAGAMENTO|PIX|TED|DEPOSITO|AGENDAMENTO)\b')
DATE = re.compile(r'\bDATA(?: D[AO] (?:TRANSACAO|PAGAMENTO|TRANSFERENCIA|DEBITO))?\s*:\s*(\d{2}/\d{2}/\d{4})\b')


def unique_date(values):
    dates=set(values)
    if len(dates)==1:
        try:
            return datetime.strptime(dates.pop(),'%d/%m/%Y').date().isoformat()
        except ValueError:
            pass
    return ''


def receipt(text):
    # O campo Banco isolado costuma pertencer ao favorecido.
    kind = ('Comprovante bancário' if re.search(r'\b(?:BANCARIA|PIX|TED|INTERNET BANKING|CONTA DE DEBITO|AGENCIA)\b',text)
            else 'Comprovante')
    if len(RECEIPT.findall(text)) != 1:
        return kind,Titles(kind,kind)
    issuers = {BANKS[key] for key in ISSUER.findall(text)+CHANNEL.findall(text)}
    bank = issuers.pop() if len(issuers)==1 else ''
    # Não confundir a modalidade com referências no rodapé ou campos pessoais.
    top = re.split(r'(?m)^(?:N[º°O. ]* DE CONTROLE|CONTA DE |FAVORECIDO|DESTINATARIO|BENEFICIARIO|CHAVE |CPF|CNPJ)',text[:350])[0]
    methods = set(re.findall(r'\b(?:TED|PIX|DOC)\b',top))
    if 'AGENDAMENTO' in top:
        method = 'Agendamento'
    elif methods:
        method = methods.pop() if len(methods)==1 else ''
        if method=='PIX':
            method='Pix'
    elif 'TRANSFERENCIA' in top:
        method = 'Transferência'
    elif 'PAGAMENTO' in top:
        method = 'Pagamento'
    elif 'DEPOSITO' in top:
        method = 'Depósito'
    else:
        method = ''
    date=unique_date(DATE.findall(text))
    if bank:
        kind = 'Comprovante bancário'
    name = 'Comprovante '+bank if bank else kind
    detail = ' - '.join(filter(None,(name,method,date)))
    if len(detail)>50:
        detail = ' - '.join(filter(None,(name,method)))
    descriptive = name if bank or not method else name+' - '+method
    return kind,Titles(descriptive,detail)


def social(text):
    if 'SUA PUBLICACAO' in text and 'VERIFICADORES DE FATOS' in text:
        title = 'Aviso de verificação de fatos'
        return 'Aviso de rede social',Titles(title,title+' - Facebook' if 'FACEBOOK' in text else title)
    if 'SUA PUBLICACAO' in text and re.search(r'PADROES DA\s+COMUNIDADE',text):
        return 'Aviso de rede social',Titles('Moderação de publicação','Moderação de publicação - Padrões da comunidade')
    replies = len(re.findall(r'\bCURTIR[^\w\n]{1,8}RESPONDER\b',text))
    if re.search(r'\bCURTIR[^\w\n]{1,8}COMENTAR[^\w\n]{1,8}COMPARTILHAR\b',text):
        name = 'Publicação em rede social'
        return 'Publicação',Titles(name,name+' - Com comentários' if replies else name)
    if replies>=2:
        name = 'Comentários em rede social'
        return 'Comentários',Titles(name,f'{name} - {replies} blocos visíveis')
    return None


HEADINGS = (
    ('NOTA FISCAL ELETRONICA','Nota fiscal','Nota fiscal eletrônica'),
    ('NOTA FISCAL DE SERVICOS','Nota fiscal','Nota fiscal de serviços'),
    ('BOLETO BANCARIO','Boleto','Boleto bancário'),
    ('EXTRATO BANCARIO','Extrato','Extrato bancário'),
    ('FATURA DE CARTAO DE CREDITO','Fatura','Fatura de cartão de crédito'),
    ('CONTRATO DE LOCACAO','Contrato','Contrato de locação'),
    ('CONTRATO DE COMPRA E VENDA','Contrato','Contrato de compra e venda'),
    ('CONTRATO DE PRESTACAO DE SERVICOS','Contrato','Contrato de prestação de serviços'),
    ('ORDEM DE SERVICO','Ordem de serviço','Ordem de serviço'),
    ('RECIBO DE PAGAMENTO','Recibo','Recibo de pagamento'),
    ('ATA DE REUNIAO','Ata','Ata de reunião'),
    ('PROPOSTA COMERCIAL','Proposta','Proposta comercial'),
)


def formal_title(first,text):
    for label,kind,name in HEADINGS:
        if first.startswith(label) and (len(first)==len(label) or not first[len(label)].isalnum()):
            date=unique_date(re.findall(r'\b(?:DATA DE EMISSAO|EMISSAO|DATA DO DOCUMENTO)\s*:\s*(\d{2}/\d{2}/\d{4})\b',text))
            detail=name+' - '+date if date else name
            return kind,Titles(name,detail)


def classify(text):
    """Recebe texto principal em maiúsculas sem acentos, sem metadados."""
    if len(text)>12000 or text.count('## PAGINA ')>1:
        first=next((line.strip('# *') for line in text[:500].splitlines()
                    if line.strip() and not line.startswith('## PAGINA ')), '')
        # Não misturar campos entre páginas nem inferir dados de mais de um comprovante.
        if RECEIPT.match(first):
            return 'Comprovante',''
        return formal_title(first,'') or ('','')
    lines=[l.strip() for l in text.splitlines() if l.strip() and not
           re.fullmatch(r'## PAGINA \d+|### LEITURA DA IMAGEM|[~`]{3,}\w*',l.strip())]
    if not lines:
        return '',''
    if any(RECEIPT.match(line.strip('# *')) for line in lines[:3]):
        return receipt(text)
    if 'PUBLICACAO' in text or 'CURTIR' in text:
        result = social(text)
        if result:
            return result
    if 'APOSTA' in text and 'CONCURSO' in text:
        return bets(lines)
    # Cabeçalhos formais podem conter identificadores. Só o rótulo é público.
    formal = formal_title(lines[0].strip('# *'),text)
    if formal:
        return formal
    title=heading(lines[0])
    rows=lines[1:] if title else lines
    kind=''
    if len(rows)>=2 and all(BULLET.match(row) for row in rows):
        kind='Lista'
    elif len(rows)>=3:
        for sep in (r'\t+',r'\s*\|\s*',r' {2,}'):
            cells=[re.split(sep,row.strip('| ')) for row in rows]
            if (2<=len(cells[0])<=12 and all(len(row)==len(cells[0]) and all(row) for row in cells)
                    and all(re.search('[A-Z]',cell) for cell in cells[0])):
                kind='Tabela'
                if re.fullmatch(r'[-: |]+',rows[1]):
                    rows=rows[:1]+rows[2:]
                break
    if kind:
        count=len(rows)-(kind=='Tabela')
        unit='itens' if kind=='Lista' else 'linhas'
        name=title or kind
        detail=f'{name} - {count} {unit}'
        return kind,Titles(name,detail if len(detail)<=50 else name)
    if title and rows and (' ' in title or len(rows)>=2):
        return title.split()[0],Titles(title,title)
    return '',''
