import re,subprocess,tempfile,datetime
from decimal import Decimal
from pathlib import Path
from quality import norm
from PIL import Image, ImageOps
import numpy as np

def plain(s):
    return re.sub(r'<details>.*?</details>','',s,flags=re.S)
def bill(s):
    u=norm(s)
    return 'CLARO' in u and 'VENCIMENTO' in u and ('NET VIRTUA' in u or 'MINHA CLARO' in u)
def birth(s):
    u=norm(s)
    return 'NASCIMENTO' in u and ('ASSENTO DE' in u or 'AVOS PATERNOS' in u)
def noisy(s):
    body=re.sub(r'\s','',s)
    return len(body)>90 and (sum(not c.isalnum() for c in body)>.25*len(body) or len(re.findall(r'[_~]{4,}',s))>6)
def fold(s,label):
    return '\n\n<details><summary>'+label+'</summary>\n\n~~~~text\n'+s.strip()+'\n~~~~\n\n</details>\n'
def amounts(x):
    return [Decimal(i.replace('.','').replace(',','.').replace(' ','')) for i in re.findall(r'(?<![\d.])(?:\d{1,3}(?:\.\d{3})+|\d+), *\d{2}(?!\d)',x)]
def money(x):return 'R$ '+format(x,',.2f').translate(str.maketrans(',.','.,'))
def invoice(raw):
    s=norm(plain(raw))
    lines=[x.strip() for x in s.splitlines() if x.strip() and not x.startswith(('>','#'))]
    head='\n'.join(lines[:12])
    out=['## Fatura Claro — conferência','']
    def add(k,v):
        if v:out.append('- **'+k+'** '+v)
    m=re.search(r'^([A-ZÀ-Ü .\x27-]{5,70}?) +CODIGO +VENCIMENTO',head,re.M)
    if m:add('Titular',m[1])
    m=re.search(r'^(.{5,90}?) +\d{2,4}/\d{5,} +(\d{2}/\d{2}/\d{4}) +([\d., ]+)$',head,re.M)
    totals=set()
    if m:
        add('Endereço lido',m[1])
        add('Vencimento',m[2])
        totals.update(amounts(m[3]))
    cep=re.search(r'\b\d{5}-\d{3} +[A-Z ]+? [A-Z]{2}(?= +CPF|\n|$)',head)
    if cep:add('CEP e município',cep[0])
    bairro=re.search(r'^CLARO[-: ]+([A-Z ]{4,})$',head,re.M)
    if bairro:add('Bairro',bairro[1])
    ref=re.search(r'\b(?:JANEIRO|FEVEREIRO|MARCO|ABRIL|MAIO|JUNHO|JULHO|AGOSTO|SETEMBRO|OUTUBRO|NOVEMBRO|DEZEMBRO)/20\d\d',s)
    if ref:add('Referência',ref[0].capitalize())
    for i,line in enumerate(lines):
        if 'VALOR TOTAL' in line:
            vals=amounts(line) or amounts(' '.join(lines[i+1:i+2]))
            if vals:totals.add(vals[-1])
        if re.search(r'\bNET SERVICOS\b.*\d\d/\d\d/\d{4}',line):totals.update(amounts(line))
    if len(totals)==1:add('Total lido',money(next(iter(totals))))
    elif totals:add('Totais divergentes',' / '.join(map(money,sorted(totals))))
    found=[]
    for label,regex in [('TV',r'CLARO TV *\+'),('Internet','CLARO NET VIRTUA'),('Serviços móveis','SERVICOS MOVEIS'),('Itens eventuais','ITENS EVENTUAIS')]:
        values=set()
        for line in lines:
            x=re.search(regex+r'\s+(?:R\$\s*)?([\d., ]+)$',line)
            if x:values.update(amounts(x[1]))
        if len(values)==1:found.append((label,next(iter(values))))
        elif values:add('Conferir '+label,' / '.join(map(money,sorted(values))))
    if found:
        out.extend(['','| Serviço | Valor |','|---|---:|']+['| '+label+' | '+money(v)+' |' for label,v in found])
        total=sum(v for _,v in found)
        out+=['','**Soma dos itens reconhecidos** '+money(total)]
        out+=['A soma confere com o total lido.' if totals=={total} and len(found)==4 else 'Confira os itens e o total na imagem. Há divergência ou leitura incompleta.']
    speed=re.search(r'\b([0-9SOIL]{2,5}) +MEGA\b',s)
    if speed and not speed[1].isdigit():out+=['','> Velocidade ambígua. Confira “'+speed[0]+'” no original.']
    out+=['','> Confira o endereço no original. Use a fatura original para pagamento.','','---','',raw]
    return '\n'.join(out)
def extra(im,stamp=False):
    im=ImageOps.grayscale(im)
    if im.width<2100:im=im.resize((2300,round(im.height*2300/im.width)),Image.Resampling.LANCZOS)
    a=np.array(im)
    if stamp:
        y,x=np.where(a[im.height//2:]<100)
        if not len(y):return ''
        x1,x2=np.percentile(x,[1,99]);y1,y2=np.percentile(y,[1,99])+im.height//2
        block=im.crop((max(0,x1-70),max(0,y1-60),min(im.width,x2+70),min(im.height,y2+70)))
    else:
        dark=a<165
        for i in np.flatnonzero(dark.mean(axis=1)>.27):
            a[i,~(dark[max(0,i-4)] & dark[min(i+4,len(a)-1)])]=255
        block=Image.fromarray(a)
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'read.png'
        def run(pic,mode):
            pic.save(path)
            return subprocess.check_output(['tesseract',path,'stdout','-l','por','--psm',mode],encoding='utf8',stderr=subprocess.DEVNULL,timeout=90).strip()
        result=run(block,'6')
        if not stamp:
            band=im.crop((int(im.width*.16),int(im.height*.34),int(im.width*.94),int(im.height*.54)))
            data=run(band,'11')
            result+='\n'+data
        return result
def certificate(raw):
    s=plain(raw);out=['## Certidão de nascimento — conferir no original','']
    ids=list(dict.fromkeys(re.findall(r'\bNASCIMENTO +N[. º°O:]* *(\d{1,3}(?:\.\d{3})+|\d{4,9})(?![.\d])',norm(raw))))
    if ids:out.append('- **Registro a conferir** '+' / '.join(ids))
    else:out.append('- **Registro** Leitura incompleta. Confira no original.')
    m=re.search(r'\b(\d{1,4}) +(\d{1,4}-[A-Z])\b',s)
    if m:out.extend(['- **Folha** '+m[1],'- **Livro** '+m[2]])
    months='JANEIRO FEVEREIRO MARCO ABRIL MAIO JUNHO JULHO AGOSTO SETEMBRO OUTUBRO NOVEMBRO DEZEMBRO'.split()
    date=re.search(r'NASCID.{0,25}?\( *(\d{1,2}) *\).{0,45}?DE +('+'|'.join(months)+r')\b.{0,100}?\( *([12])\.?(\d{3}) *\)',norm(s),re.S)
    if date:
        try:
            dt=datetime.date(int(date[3]+date[4]),months.index(date[2])+1,int(date[1]))
            out.append('- **Nascimento lido** '+dt.strftime('%d/%m/%Y'))
        except ValueError:pass
    names=[]
    for line in raw.splitlines():
        m=re.search(r'(?i:assento\s+de)\s+([A-ZÀ-Ü ]{5,80})',line)
        if m and len(m[1].split())>=2:names.append(m[1].strip())
    if len(set(names))==1:out.append('- **Nome a conferir** '+names[0])
    if len(set(names))>1:out.append('> Grafias divergentes. Confira o nome na imagem original. As alternativas estão na leitura abaixo.')
    else:out.append('> Verifique a grafia do nome e a filiação no documento.')
    return '\n'.join(out)+'\n\n---\n\n'+raw
def wrap(raw):
    x=plain(raw)
    if birth(x):return certificate(raw)
    if bill(x):return invoice(raw)
    return raw

def spatial_text(page, native, warnings):
    """Recompose selectable text by position, retaining the original on loss."""
    from pdfplumber.utils import extract_text, extract_words, cluster_objects
    from collections import Counter
    chars = [dict(c) for c in page.chars]
    boxes = [c for c in chars if c['text'] == '☐']
    marks = [c for c in chars if c['text']=='n' and c['fontname'].endswith('ZapfDingbats')]
    matched = []
    for mark in marks:
        near = [b for b in boxes if abs(b['x0']-mark['x0'])<=4 and abs(b['top']-mark['top'])<=5]
        if len(near)==1 and near[0]['text']=='☐':
            near[0]['text']='☒'
            matched.append(mark)
    if matched:
        chars=[c for c in chars if c not in matched]
    if marks or boxes:
        warnings.append(f'{len(matched)} marcações por sobreposição. Confira as opções no original. Caixa vazia não significa resposta negativa.')
    ordered=extract_text(chars,x_tolerance=1.7,y_tolerance=4)
    if boxes:
        words=extract_words(chars,extra_attrs=['fontname'],x_tolerance=1.7,y_tolerance=2)
        rows=cluster_objects(words,lambda w:w['top'],4)
        ordered='\n'.join(' '.join(w['text'] for w in sorted(row,key=lambda w:w['x0'])) for row in rows)
    def letters(s):
        return Counter(c for c in s if c.isalnum())
    if not ordered or letters(native)-letters(ordered):
        warnings.append('Ordem dos campos incerta. Confira os rótulos no original.')
        return native
    return ordered

def ambiguous_digits(native, image):
    for number in re.findall(r'(?<!\d)\d{3}\.?\d{3}\.?\d{3}-?\d{2}(?!\d)',native):
        digits=re.sub(r'\D','',number)
        for token in re.findall(r'(?<!\w)[0-9BOIS]{3}\.?[0-9BOIS]{3}\.?[0-9BOIS]{3}-?[0-9BOIS]{2}(?!\w)',image):
            clean=re.sub('[.-]','',token)
            if clean!=digits and clean.translate(str.maketrans('BOIS','8015'))==digits:
                yield f'Divergência entre texto ({number}) e imagem ({token}). Confira no original antes de usar.'
