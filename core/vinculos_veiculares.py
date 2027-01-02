"""Vínculos documentais por papel, com referências locais e sem inferir parentesco."""
from collections import defaultdict
from dataclasses import dataclass, replace
import re

import campos_veiculares
import cnpjcheck
import cpfcheck
import cruzamento
import forms
import placas
import renavam
import veiculos
import vin
from quality import norm

SECTION = 'Pessoas e veículos'
SURNAMES = 'Coincidências de sobrenomes em documentos veiculares'
OWNER = 'Proprietário indicado'
PREVIOUS = 'Proprietário anterior'
ROLE = re.compile(r'\b(PROPRIETARI[OA](?: ANTERIOR| ATUAL)?|NOME ANTERIOR|'
                  r'VENDEDOR[A]?|ALIENANTE|COMPRADOR[A]?|ADQUIRENTE)\b')
NAME = re.compile(r'\b(?:NOME(?:\s*/\s*(?:ENDERECO|RAZAO SOCIAL))?|RAZAO SOCIAL)\b')
PERSON_ID = re.compile(r'\b(?:CPF|CNPJ|CPFICNPJ)\b')
COMPANY = re.compile(r'\b(?:LTDA|S/?A|EIRELI|EPP|MEI|LIMITADA)\b|\bS\.A\b')
STOP = re.compile(r'\b(?:PLACA|CHASSI|RENAVAM|SEGURANCA|MOTOR|CATEGORIA|ENDERECO|'
                  r'ASSINATURA|EXERCICIO|OBSERVACOES|MARCA|DATA|SEGURO|CONTRAN|DETRAN|'
                  r'CPF|CNPJ|CEP|NOME|MUNICIPIO|LOCAL|CNH|CODIGO|VALOR|FIRMA)\b')
PARTICLES = {'DA','DAS','DE','DO','DOS','E','DEL','DI','VAN','VON','FILHO','NETO','JUNIOR','SOBRINHO'}


@dataclass(frozen=True)
class Party:
    role: str
    name: str
    line: int
    key: tuple | None
    id_line: int
    issue: str


def role_of(label):
    if 'ANTERIOR' in label:
        return PREVIOUS
    if label.startswith(('VENDEDOR','ALIENANTE')):
        return 'Vendedor'
    if label.startswith(('COMPRADOR','ADQUIRENTE')):
        return 'Comprador'
    return OWNER


def name_value(text):
    # Um número mascarado ou impresso na coluna esquerda pode preceder o nome.
    text = re.sub(r'^\s*(?:\*{3,}|\d{12})\s+','',text)
    text = re.split(r'\s{2,}(?=PARA |SEGURO |CPF|CNPJ|DADOS |ASSINADO |CAT\b)|\s*\|',text,flags=re.I)[0]
    text = ' '.join(text.strip(' "•:*|=-.,').split())
    text = re.split(r'\s+(?=CPF\b|CNPJ\b)',text,flags=re.I)[0]
    if STOP.search(norm(text)) or ROLE.search(norm(text)):
        return ''
    if not 2<=len(text.split())<=14 or not re.fullmatch(r"[A-ZÀ-Ü0-9.'’&/ -]+",text,re.I):
        return ''
    if not COMPANY.search(norm(text)) and re.search(r'[0-9/&]',text):
        return ''
    return text if sum(len(w)>=2 for w in text.split())>=2 else ''


def anchors(lines,model):
    transfer = model in (veiculos.ATPV,veiculos.RECEIPT)
    for i,line in enumerate(lines):
        upper = norm(line)
        roles = list(ROLE.finditer(upper))
        if len(roles)>1 or 'ASSINATURA' in upper:
            yield i,None,''
            continue
        if roles:
            match = roles[0]
            yield i,role_of(match[0]),line[match.end():]
            continue
        name = NAME.search(upper)
        if not name:
            continue
        before = upper[:name.start()].strip(' "•*-|:')
        if before and not re.fullmatch(r'(?:\d{12}|NUMERO DO CRV)',before):
            continue
        if not transfer:
            if i and ROLE.search(norm(lines[i-1])) and not before:
                continue
            role = 'Pessoa indicada' if model==veiculos.PARTIAL else OWNER
            yield i,role,line[name.end():]


def parties(raw,model):
    lines = forms.plain(raw).splitlines()
    starts = list(anchors(lines,model))
    for n,(i,role,tail) in enumerate(starts):
        if not role:
            continue
        end = min(i+9, starts[n+1][0] if n+1<len(starts) else len(lines))
        block = [tail,*lines[i+1:end]]
        names = []
        documents = {}
        for offset,line in enumerate(block):
            upper = norm(line)
            if offset and re.search(r'\b(?:CHASSIS?|RENAVAM|OBSERVACOES|CODIGO DE SEGURANCA|SEGURO DPVAT)\b',upper):
                break
            if offset<=2 and not names:
                m = NAME.match(upper.strip())
                candidate = name_value(line.strip()[m.end():] if m else line)
                if candidate:
                    names.append((candidate,i+offset+1))
            # Não aproveitar números soltos, códigos do documento ou CNPJ do seguro.
            if re.search(r'\b(?:SEGURADORA|BANCO|FINANCEIRA|CREDOR|ARRENDATARIO)\b',upper) and offset and names:
                break
            if not (PERSON_ID.search(upper) or
                    (offset and (PERSON_ID.search(norm(block[offset-1])) or
                                 re.search(r'CNPJ.?.*PLACA',norm(block[offset-1]))))):
                continue
            for number in cpfcheck.scan(line):
                documents.setdefault(('CPF',number),i+offset+1)
            for number in cnpjcheck.scan(line):
                documents.setdefault(('CNPJ',number),i+offset+1)
        if not names:
            continue
        name,line_no = names[0]
        key = next(iter(documents)) if len(documents)==1 else None
        issue = ''
        if key:
            kind,value = key
            valid = cpfcheck.valid(value) if kind=='CPF' else cnpjcheck.valid(value)
            if not valid or (kind=='CPF' and COMPANY.search(norm(name))):
                issue = kind+' a conferir'
            if kind=='CPF' and any(num!=value for _,num in campos_veiculares.CROP.findall(raw)):
                issue = 'CPF divergente no recorte'
        elif documents:
            issue = 'vários identificadores próximos'
        else:
            issue = 'sem identificador associado'
        yield Party(role,name,line_no,None if issue else key,documents.get(key,0),issue)


def name_notes(raw,name):
    # Exibir só variantes próximas repetidas, sem substituir o nome do perfil.
    pattern = (r'<details><summary>Recorte veicular · Nome · ([^<]+)</summary>\s*'
               r'~~~~text\s*([^\n]+)\n([^\n]+)\s*~~~~\s*</details>')
    choices = []
    for sources,original,other in re.findall(pattern,raw):
        if original!=name or not name_value(other):
            continue
        if len(set(sources.split(' / ')))>=2:
            choices.append(other)
    if choices:
        return ' · [CONFERIR] Outra grafia repetida no recorte — '+' / '.join(dict.fromkeys(choices))
    return ''


def describe(p,raw):
    note = p.issue if not p.key else p.key[0]+' '+cruzamento.identifier(*p.key)
    if p.id_line:
        note += f' (linha {p.id_line})'
    if p.issue=='CPF divergente no recorte':
        preferred = campos_veiculares.preferred_cpf(raw)
        if preferred:
            note += ' · [PROVÁVEL] '+cruzamento.identifier('CPF',preferred)+' pelo cálculo, sem vínculo automático'
    return f'{p.role} · {p.name} (linha {p.line}) · '+note+name_notes(raw,p.name)


def report(raw):
    parts = re.split(r'(?m)^## Página (\d+) *$',raw)
    pages = zip(parts[1::2],parts[2::2]) if len(parts)>1 else [('1',raw)]
    rows = []
    for page,text in pages:
        model = veiculos.classify(text)
        if model:
            rows.extend(f'- Página {page} · [CONFERIR] '+describe(p,text) for p in parties(text,model[0]))
    return '## '+SECTION+'\n\n'+'\n'.join(rows)+'\n\n' if rows else ''


def vehicle(raw):
    # Somente chaves únicas por campo. A placa serve de referência, não de chave de união.
    _,diff,notice,numbers = renavam.check(raw,'')
    ids = {}
    if len(numbers)==1:
        ids['RENAVAM'] = next(iter(numbers))
    text = forms.plain(raw)
    chassis = {v.upper() for v in vin.candidates(text) if vin.assess(v,*vin.context(text))[0]}
    if len(chassis)==1:
        ids['Chassi'] = next(iter(chassis))
    evidence = {field:placas.Evidence() for field in ('atual','anterior')}
    fields,_ = placas.readings(raw,evidence)
    current = fields['atual']
    plates = {v for v,uf in current}
    if len(plates)==1 and not placas.inconclusive(raw,'atual'):
        ids['Placa'] = placas.display(next(iter(plates)))
    hint = ''
    if len(plates)>1:
        common = {c for c,_ in fields['anterior']}
        best,_ = evidence['atual'].choose(current,{k for k in current if k[0] in common})
        if best:
            hint = 'Placa '+placas.display(best[0])+' [PROVÁVEL]'
    label = ' · '.join(k+' '+v+(' [CONFERIR]' if k=='RENAVAM' and (diff or notice) else '')
                       for k,v in ids.items())
    if hint:
        label = ' · '.join(filter(None,(label,hint)))
    return ids,label or 'veículo a conferir'


class Links:
    def __init__(self):
        self.pages = {}
        self.names = defaultdict(set)
        self.rows = []
        self.partial = {}

    def collect(self,raw,ref,ids,index,source,warnings):
        model = veiculos.classify(raw)[0]
        participants = list(parties(raw,model))
        keys,label = vehicle(raw)
        self.pages[ref] = keys
        for p in participants:
            if p.key and p.key not in ids:
                p = replace(p,key=None,issue='identificador a conferir')
            if name_notes(raw,p.name):
                warnings.append(f'- {source(ref)} · {p.role} — grafias diferentes. Confira Pessoas e veículos.')
            self.rows.append(f'- {source(ref)} · {label} · [CONFERIR] '+describe(p,raw))
            if p.key:
                group = cruzamento.profile_key(*p.key)
                index.put(group,'NOME' if p.key[0]=='CPF' else 'RAZAO SOCIAL',p.name,ref)
                index.put(group,'Veículos e papéis',p.role+' · '+label,ref)
            if (not p.key or p.key[0]=='CPF') and not COMPANY.search(norm(p.name)):
                self.names[p.name,p.key].add(ref)

        if keys and participants and not any(p.key and p.key in ids for p in participants):
            self.partial[ref] = label

    def finish(self,profiles,source,conflicts,linked):
        if self.partial:
            profiles['Vínculo documental parcial'] = [
                f'- {source(ref)} · {label} · nome e veículo no documento, sem associação segura por CPF ou CNPJ.'
                for ref,label in self.partial.items()]
            linked.update(i for i,page in self.partial)
        groups = defaultdict(list)
        for ref,keys in self.pages.items():
            for k,v in keys.items():
                groups[k,v].append(ref)
        repeats = []
        for (kind,value),refs in sorted(groups.items()):
            if len({r[0] for r in refs})<2:
                continue
            detail = f'{kind} {value} — '+', '.join(map(source,refs))
            divergent = [k for k in ('RENAVAM','Chassi') if
                         len({self.pages[r][k] for r in refs if k in self.pages[r]})>1]
            if divergent:
                conflicts.append('- '+detail+' · divergência de '+' e '.join(divergent)+'. Conferir os veículos.')
            else:
                repeats.append('- [COINCIDENTE] '+detail+'.')
                if kind!='Placa':
                    linked.update(i for i,_ in refs)
        if self.rows:
            profiles[SECTION] = self.rows+['\n> Papéis conforme cada documento. Confira a grafia na transcrição e a titularidade na data de interesse.']
        if repeats:
            profiles['Identificadores veiculares repetidos'] = repeats
        by_word = defaultdict(set)
        for name,key in self.names:
            words = [w for w in norm(name).split()[1:] if len(w)>2 and w not in PARTICLES and w.isalpha()]
            for word in words[-2:]:
                by_word[word].add((name,key))
            if len(words)>=2:
                by_word[' '.join(words[-2:])].add((name,key))
        matches = defaultdict(list)
        for word,people in by_word.items():
            if len({norm(n) for n,k in people})<2:
                continue
            if len({k or norm(n) for n,k in people})<2:
                continue
            if len({i for p in people for i,page in self.names[p]})>=2:
                matches[frozenset(people)].append(word)
        rows = []
        for people,words in matches.items():
            parts = [name+' ('+cruzamento.refs(self.names[name,key])+')'
                     for name,key in sorted(people,key=lambda p:(min(self.names[p]),p[0],p[1] or ()))]
            longest = [w for w in words if not any(w in other.split() for other in words if other!=w)]
            rows.append('- '+' / '.join(longest)+' — '+' · '.join(parts))
        if rows:
            profiles[SURNAMES] = ['> Indícios de grafia comum. Não comprovam parentesco nem identidade.','']+rows
