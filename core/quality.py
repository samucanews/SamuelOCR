import datetime,difflib,json,re,subprocess,unicodedata
import numpy as np
from PIL import Image,ImageFilter,ImageOps

def norm(s):
    return ''.join(c for c in unicodedata.normalize('NFD',s.upper()) if not unicodedata.combining(c))
def cnh(s):
    t=norm(s)
    return any(difflib.SequenceMatcher(None,'CARTEIRA NACIONAL DE HABILITACAO',x.strip(' *|-/')[:32]).ratio()>.81 for x in t.splitlines()) or ('DRIVER LICENSE' in t and 'NACIONALIDADE' in t and 'REGISTRO' in t)
def warnings(s):
    out=[]
    for v in re.findall(r'(?<!\d)\d{1,2}/\d{1,2}/\d{2,4}(?!\d)',s):
        if len(v.split('/')[-1])!=4:out.append('Ano incompleto ou abreviado em '+v)
        elif not 1900<=int(v[-4:])<=datetime.date.today().year+15:out.append('Ano fora da faixa esperada em '+v)
    return out
def differences(a,b,engine='Vision'):
    if not a or not b:return []
    out=[]
    def fields(t):
        patterns={'Prazo':r'\b(\d{1,4})\s+DIAS?\b','Matrícula':r'MATRICULA\s*N?[°ºO.]?\s*([\d.]+\d)','Valor':r'R\$\s*([\d.]+,\d\d)','Data':r'\b(\d{1,2}/\d{1,2}/\d{4})\b'}
        return {k:re.findall(p,norm(t)) for k,p in patterns.items()}
    aa,bb=fields(a),fields(b)
    for k,x in aa.items():
        y=bb[k]
        if x and y and set(x)!=set(y):
            out.append(k+' divergente — '+engine+' ['+', '.join(x[:10])+'] / Tesseract ['+', '.join(y[:10])+']. Confira no original.')
    def lines(s):
        for line in norm(s).splitlines():
            key=' '.join(re.findall('[A-Z]{2,}',line))
            if len(key)>8:yield key,re.findall(r'\b\d{1,4}\b',line)
    pool=list(lines(b))[:300]
    for key,nums in list(lines(a))[:300]:
        if not nums:continue
        score,other=max(((difflib.SequenceMatcher(None,key,k).ratio(),v) for k,v in pool if v and abs(len(k)-len(key))<len(key)*.35),default=(0,[]))
        if score>.83 and nums!=other and len(nums)==len(other):
            out.append('Conferir linha “'+key[:45]+'” — '+engine+' '+', '.join(nums)+' / Tesseract '+', '.join(other))
        if len(out)>=8:break
    return out
def rectify(im,boxes):
    for pts in sorted(boxes,key=lambda p:np.prod(np.ptp(p,axis=0)),reverse=True):
        a=np.array(pts,dtype=float)
        if np.prod(np.ptp(a,axis=0))<.24:continue
        a=np.clip(a+(a-a.mean(axis=0))*.035,0,1)*im.size
        sides=np.linalg.norm(a-np.roll(a,-1,axis=0),axis=1)
        w,h=int(max(sides[::2])),int(max(sides[1::2]))
        if min(w,h)<250:continue
        mat=[]
        for (x,y),(u,v) in zip([(0,0),(w,0),(w,h),(0,h)],a):
            mat.extend([[x,y,1,0,0,0,-x*u,-y*u],[0,0,0,x,y,1,-x*v,-y*v]])
        co=np.linalg.solve(mat,a.flatten())
        return im.transform((w,h),Image.Transform.PERSPECTIVE,co,Image.Resampling.BICUBIC)
    return im
def prepare(im,path,helper):
    try:
        if helper is None:
            from second import rectangles
            boxes=rectangles(im)
        else:boxes=json.loads(subprocess.check_output([helper,path,'rect'],timeout=30,stderr=subprocess.DEVNULL))
        im=rectify(im,boxes)
    except (ImportError,OSError,ValueError,subprocess.SubprocessError,np.linalg.LinAlgError):pass
    if max(im.size)<1700:im=im.resize(tuple(i*2 for i in im.size),Image.Resampling.LANCZOS)
    return im.filter(ImageFilter.UnsharpMask(radius=1.4,percent=95,threshold=4))
def local(im):
    bg=im.resize((max(1,im.width//40),max(1,im.height//40))).filter(ImageFilter.GaussianBlur(1)).resize(im.size)
    arr=np.asarray(im,dtype=np.float32)
    return Image.fromarray(np.clip(arr*235/np.maximum(np.asarray(bg),55),0,255).astype('uint8'))

def family_lines(lines):
    for i, line in enumerate(lines):
        if not re.search(r'\bFILI(?:L)?ACAO\b',norm(line)):
            continue
        names=[]
        for row in lines[i+1:i+5]:
            text=norm(row)
            if re.search(r'PERMISSAO|\bACC\b|CAT[ .]|REGISTRO|VALIDADE|HABILITA',text):
                break
            banner=re.search(r'VALIDA EM TODO O TERRITORIO NACIONAL\s+\d+\s*',text)
            if banner:
                row=row[:banner.start()]+row[banner.end():]
            row=row.strip(' |.-')
            if not row:
                continue
            if not re.fullmatch(r"[A-ZÀ-Ü'’-]+(?: [A-ZÀ-Ü'’-]+){0,12}",row):
                return ''
            if names and ' ' not in row:
                names[-1]+=' '+row
            else:
                names.append(row)
        if 1<=len(names)<=2 and all(' ' in name for name in names):
            return ' / '.join(names)+' (conferir grafia e divisão das linhas no original)'
    return ''

def old_license(raw):
    sections=[raw.split('<details>')[0]]+re.findall(r'<summary>Leitura alternativa.*?</summary>(.*?)</details>',raw,re.S)
    date=r'\d{2}/\d{2}/\d{4}'
    records=[]
    for part in sections:
        lines=[' '.join(l.strip(' |•').split()) for l in part.splitlines() if l.strip() and not l.startswith(('>','#'))]
        doc={}
        for i,line in enumerate(lines):
            n=norm(line)
            prev=norm(lines[i-1]) if i else ''
            if i and 'IDENTIDADE' in n and ('DOC' in n or 'EMISSOR' in n):
                name=lines[i-1]
                if re.fullmatch(r"[A-ZÀ-Ü'’-]+(?: [A-ZÀ-Ü'’-]+){1,12}",name) and not re.search('NACIONAL|TRANSITO|HABILITA|MINISTERIO|REPUBLICA|SOBRENOME|NASCIMENTO|BRASIL|VALIDADE|EMISSAO',norm(name)):
                    doc['Nome']=name
            m=re.search(r'(\d{3}\.\d{3}\s*\.\d{3}-\d{2})\D{0,5}('+date+')',line)
            if m:
                doc['CPF']=m[1].replace(' ','');doc['Nascimento']=m[2]
            m=re.search(r'(?<!\d)(\d{11})\D{1,8}('+date+r')\D{1,8}('+date+')',line)
            if m and 'REGISTRO' in prev:
                doc.update({'Registro':m[1],'Validade':m[2],'Primeira habilitação':m[3]})
            if 'IDENTIDADE' in prev and 'EMISSOR' in prev:
                rg=re.fullmatch(r'([A-Z]{0,2}[0-9][0-9.-]{3,14}) (SSP|PC|DETRAN) ([A-Z]{2})',line)
                if rg:doc['Identidade']=rg[1]+' · '+rg[2]+'/'+rg[3]
            if 'FILIACAO' in n:
                doc['Filiação']='Confira a grafia e a separação dos nomes no original.'
            if 'OBSERVACOES' in n:
                doc['Observações']='Confira o campo no original, inclusive códigos curtos.'
            ds=re.findall(date,line)
            if 'EMISSAO' in prev and len(ds)==1:doc['Emissão']=ds[0]
            if 'CAT' in prev and 'HAB' in prev and re.search(r'(?:^|\s)(A[B-E]?|[B-E])$',n):doc['Categoria']=n.split()[-1]
        records.append(doc)
    family=family_lines([' '.join(line.split()) for line in sections[0].splitlines() if line.strip()])
    if family:
        for record in records:
            record.pop('Filiação',None)
        records[0]['Filiação']=family
    if not any('Nascimento' in d and ('Registro' in d or 'Nome' in d) for d in records):return []
    out=[]
    for k in ['Nome','Nascimento','CPF','Identidade','Registro','Categoria','Primeira habilitação','Emissão','Validade','Filiação','Observações']:
        v=list(dict.fromkeys(d[k] for d in records if k in d))
        if not v:continue
        if len(v)>1:out.append((k,'Conferir no original. Leituras divergentes.'));continue
        if re.fullmatch(date,v[0]):
            try:datetime.datetime.strptime(v[0],'%d/%m/%Y')
            except ValueError:out.append((k,'Data inválida. Conferir no original.'));continue
        out.append((k,v[0]))
    return out
