import review
import forms
import quality
from pathlib import Path
import sys,subprocess,tempfile,json,re,statistics,datetime,os
import pypdfium2 as pdf
from PIL import Image,ImageOps,ImageSequence
src,dest=map(Path,sys.argv[1:])
helper=Path(__file__).with_name('vision') if sys.platform=='darwin' else None
notes=[];audit=[];scope='Arquivo';unit=0
def check(s):
    for v in re.findall(r'(?<!\d)(?:\d{3}\.?\d{3}\.?\d{3}-\d{2}|\d{2}\.?\d{3}\.?\d{3}/\d{4}-\d{2})(?!\d)',s):
        a=list(map(int,re.sub(r'\D','',v)))
        for n in [len(a)-2,len(a)-1]:
            w=list(range(n+1,1,-1)) if len(a)==11 else [(n-i-1)%8+2 for i in range(n)]
            if len(set(a))==1 or (11-sum(x*y for x,y in zip(a,w))%11)%11%10!=a[n]:
                notes.append('Conferir dígitos de '+v);break
    for v in re.findall(r'\b\d\d/\d\d/\d{4}\b',s):
        try: datetime.datetime.strptime(v,'%d/%m/%Y')
        except ValueError: notes.append('Data inválida na leitura '+v)
def deskew(im):
    sample=im.copy();sample.thumbnail((650,850))
    mask=sample.convert("L").point(lambda p:255 if p<145 else 0)
    def score(a):
        rows=mask.rotate(a).resize((1,mask.height),Image.Resampling.BOX).tobytes()
        return sum((a-b)**2 for a,b in zip(rows,rows[1:]))
    angle=max(range(-6,7),key=lambda i:score(i/2))/2
    return im.rotate(angle,Image.Resampling.BICUBIC,expand=True,fillcolor="white") if angle and score(angle)>1.3*score(0) else im
def recognize(im,photo=False):
    global unit
    unit+=1
    label=scope+' · imagem '+str(unit)+' — '
    start=len(notes)
    try: value=read_image(im,photo)
    except (OSError,subprocess.SubprocessError,ValueError,RuntimeError,IndexError):
        value=''
    if not value.strip():notes.append('Nenhum texto reconhecido. Conferir a imagem original.')
    for msg in notes[start:]:audit.append(label+msg)
    del notes[start:]
    return value

def read_image(im,photo=False):
    im=im.convert('RGB')
    im.thumbnail((4500,4500))
    if max(im.size)<1000: im=im.resize((im.width*2,im.height*2),Image.Resampling.LANCZOS)
    with tempfile.TemporaryDirectory() as folder:
        path=Path(folder)/'page.png'
        im.save(path)
        if photo:
            original=im
            im=quality.prepare(im,path,helper)
            im=deskew(im)
            im.save(path)
        rows=[]
        try:
            if helper is None:
                from second import recognize_windows
                rows=recognize_windows(im)
            else:
                rows=json.loads(subprocess.check_output([helper,path],stderr=subprocess.DEVNULL,timeout=90))
        except Exception: notes.append(('Apple Vision' if helper else 'RapidOCR')+' indisponível. Leitura pelo Tesseract.')
        lines=[]
        for r in sorted(rows,key=lambda r:r['y']):
            if not lines or r['y']-lines[-1][0]['y']>r['h']*.5: lines.append([])
            lines[-1].append(r)
        apple='\n'.join('  '.join(r['text'] for r in sorted(line,key=lambda r:r['x'])) for line in lines)
        gray=deskew(ImageOps.autocontrast(im.convert('L'),cutoff=1))
        if photo: gray=quality.local(gray)
        gray.save(path)
        versions={}
        weak={}
        def tess(mode):
            data=subprocess.check_output(['tesseract',path,'stdout','-l','por+eng','--psm',mode,'tsv'],timeout=120,encoding='utf8')
            lines={};scores=[]
            for row in data.splitlines()[1:]:
                a=row.split('\t',11)
                if len(a)==12 and a[11].strip():
                    lines.setdefault(tuple(a[1:5]),[]).append(a[11]);scores.append(float(a[10]))
            answer='\n'.join(' '.join(x) for x in lines.values())
            if answer:versions[answer]='Tesseract '+mode+' · tentativa '+str(len(versions)+1)
            pos=0;weak[answer]=[]
            for i,words in enumerate(lines.values(),1):
                doubtful=[w for w,c in zip(words,scores[pos:pos+len(words)]) if c<50 and len(review.clean(w))>=3]
                pos+=len(words)
                if doubtful:weak[answer].append('Tesseract L'+str(i)+' · baixa confiança em '+review.quote(' '.join(doubtful)))
            return answer,statistics.mean(scores) if scores else 0
        def attempt(mode):
            try:return tess(mode)
            except (OSError,subprocess.SubprocessError):
                notes.append('Falha em uma tentativa do Tesseract.');return '',0
        t,conf=attempt('3')
        if conf<70 or len(t)<25:
            alt,c=attempt('6')
            if len(alt)>len(t)*.65 and c>conf: t,conf=alt,c
        if photo:
            ImageOps.autocontrast(original.convert("L")).save(path)
            raw,rc=attempt("3")
            if (rc>conf and len(raw)>=.75*len(t)) or (len(raw)>1.5*len(t) and rc>45):t,conf=raw,rc
        use=bool(apple) and len(apple)>=len(t)*.65 and statistics.mean(r['confidence'] for r in rows)>=.55
        if apple and not t:use=True
        main,other=(apple,t) if use else (t,apple)
        if apple and t:
            notes.extend(review.compare(apple,t))
            notes.extend(quality.differences(apple,t))
        else:notes.append('Comparação entre os dois mecanismos indisponível.')
        for i,line in enumerate(lines,1):
            if any(r['confidence']<.5 for r in line):
                notes.append('Vision L'+str(i)+' · baixa confiança em '+review.quote(apple.splitlines()[i-1]))
        if not use:notes.extend(weak.get(t,[]))
        if main:notes.append('Leitura principal por '+('Apple Vision' if use else 'Tesseract')+'.')
        if other and other.strip()!=main.strip():
            main+=forms.fold(other,'Leitura alternativa ('+('Tesseract' if use else 'Apple Vision')+')')
        for version,tag in versions.items():
            if version!=t and version!=apple:main+=forms.fold(version,tag)
        if not main.strip():return ''
        if photo and forms.birth(main):
            try:main+=forms.fold(forms.extra(original),'Segunda leitura do formulário')
            except (subprocess.SubprocessError,OSError):notes.append('Falha na leitura complementar.')
        if quality.cnh(main):
            notes.extend(quality.warnings(main.split('<details>')[0]))
        if photo and len(main.strip())<12: notes.append('Pouco texto reconhecido. Confira o enquadramento.')
        return main
def finish(text):
    check(re.sub(r'<details>.*?</details>','',text,flags=re.S))
    out=text.strip()
    audit.extend(scope+' — '+x for x in notes)
    notes.clear()
    return out
if src.suffix.lower()=='.pdf':
    doc=pdf.PdfDocument(src)
    layout=None
    try:
        import pdfplumber
        layout=pdfplumber.open(src)
    except Exception:
        audit.append('Organização por posição indisponível. Confira a ordem dos campos.')
    pages=[];used=False
    for number,page in enumerate(doc,1):
        scope='Página '+str(number);unit=0
        text=page.get_textpage().get_text_bounded().strip()
        if not text or forms.noisy(text):
            used=True
            native_before=text
            try:text=recognize(page.render(scale=min(300/72,4800/max(page.get_size()))).to_pil())
            except Exception:
                text=''
                audit.append(scope+' — não foi possível ler a página. Confira o original.')
            if native_before:text+=forms.fold(native_before,"Texto embutido no PDF")
        else:
            if layout:
                try:
                    sheet=layout.pages[number-1]
                    text=forms.spatial_text(sheet,text,notes)
                    sheet.close()
                except Exception:
                    notes.append('Confira a ordem dos campos no original.')
            for obj in page.get_objects(filter=[pdf.raw.FPDF_PAGEOBJ_IMAGE]):
                w,h=obj.get_px_size()
                if max(w,h)<70 or min(w,h)<12:
                    audit.append(scope+" — Há imagens muito pequenas. Confira detalhes no original.");continue

                try: im=obj.get_bitmap().to_pil().convert('RGB')
                except Exception:
                    try: im=obj.get_bitmap(render=True).to_pil().convert('RGB')
                    except Exception:
                        audit.append(scope+' — imagem não extraída. Conferir no original.')
                        continue
                start=len(audit)
                extra=recognize(im)
                if not extra and not any("falha" in msg.lower() for msg in audit[start:]):
                    audit[start:]=[scope+' — Imagem incorporada sem leitura. O texto da página foi extraído. Confira se há dados na imagem.']
                if extra:
                    notes.extend(forms.ambiguous_digits(text,extra))
                if extra and ' '.join(extra.split()) not in ' '.join(text.split()):
                    text+='\n\n### Leitura da imagem\n\n'+extra
                    used=True
        native,sep,read=text.partition('### Leitura da imagem')
        if sep and (forms.noisy(native) or forms.birth(text) or 'AUTENTICO ESTE' in quality.norm(read)):
            text='### Leitura da imagem'+read+forms.fold(native,'Texto embutido no PDF — conferir')
        stamp='AUTENTICO ESTE' in quality.norm(text)
        if forms.birth(text) or stamp:
            try:
                view=page.render(scale=min(2600/page.get_width(),4500/max(page.get_size()))).to_pil()
                supplemental=forms.extra(view,stamp)
                if supplemental:text+=forms.fold(supplemental,'Leitura complementar do selo' if stamp else 'Segunda leitura do formulário')
                used=True
            except (subprocess.SubprocessError,OSError):notes.append('Falha na leitura complementar.')
        if not forms.plain(text).strip():audit.append(scope+' — sem texto principal. Consulte o original.')
        pages.append(finish(text));page.close()
    if layout:layout.close()
    result='\n\n'.join('## Página '+str(i)+'\n\n'+(s or '> Página sem texto reconhecido.') for i,s in enumerate(pages,1))
else:
    with tempfile.TemporaryDirectory() as folder:
        if src.suffix.lower() in ('.heic','.heif') and helper is None:
            import pillow_heif
            pillow_heif.register_heif_opener()
        elif src.suffix.lower() in ('.heic','.heif'):
            path=Path(folder)/'photo.png'
            subprocess.run(['/usr/bin/sips','-s','format','png',src,'--out',path],check=True,stdout=subprocess.DEVNULL);src=path
        with Image.open(src) as im:
            frames=[]
            for i,frame in enumerate(ImageSequence.Iterator(im),1):
                scope='Página '+str(i);unit=0
                frames.append('## '+scope+'\n\n'+(finish(recognize(ImageOps.exif_transpose(frame),True)) or '> Conferir original.'))
            result='\n\n'.join(frames)
def summarize(raw):
    s=re.sub(r'<details>.*?</details>','',raw,flags=re.S)
    legacy=quality.old_license(raw) if quality.cnh(raw) or ("REGISTRO" in raw and "HABILITA" in raw and "IDENTIDADE" in raw) else []
    if not legacy and not quality.cnh(s):
        if 'REGISTRO DE IMOVEIS' in quality.norm(s):
            m=re.search(r'MATRICULA\s*N?[°ºO.]?\s*([\d.]+\d)',quality.norm(s))
            if m:return '## Matrícula '+m[1]+' — conferir no original\n\n'+raw
        return raw
    rows=[]
    def field(label,value):
        if value:rows.append('- **'+label+'** '+value)
    dates=r'\d{2}/\d{2}/\d{4}'
    lines=[x.strip(' |') for x in s.splitlines() if x.strip()]
    for k,v in legacy:field(k,v)
    for i,line in enumerate([] if legacy else lines):
        if 'NOME E' in quality.norm(lines[i-1]) and not re.search(dates,line) and re.fullmatch(r"[A-ZÀ-Ü '’-]{8,}",line):
            field('Nome para conferência',line)
        if 'NACIONALIDADE' in lines[i-1] and 'BRASILEIRO(A)' in line:field('Nacionalidade','BRASILEIRO(A)')
        prev=lines[i-1].upper() if i else ''
        ds=re.findall(dates,line)
        if 'SOBRENOME' in prev and len(ds)==1:
            name=line.split(ds[0])[0].strip(' |')
            if re.fullmatch(r"[A-ZÀ-Ü '’-]{6,}",name):field('Nome',name)
            field('Primeira habilitação',ds[0])
        if 'NASCIMENTO' in prev and len(ds)==1:field('Nascimento',line)
        if 'VALIDADE' in prev and len(ds)==2 and not quality.warnings(line):
            field('Emissão',ds[0]);field('Validade',ds[1])
        m=re.search(r'(\d{3}\.\d{3}\.\d{3}-\d{2})[ |]+(\d{11})[ |]+([A-E]{1,2})\b',line)
        if m and 'CPF' in prev:
            for label,v in zip(['CPF','Registro','Categoria'],m.groups()):field(label,v)
        if 'NACIONALIDADE' in prev and line in ['BRASILEIRO','BRASILEIRA']:field('Nacionalidade',line)
        if 'FILIAÇÃO' in line.upper():
            names=lines[i+1:i+3]
            if len(names)==2 and all(re.fullmatch(r"[A-ZÀ-Ü '’-]{6,}",n) for n in names):field('Filiação',' / '.join(names))
            else:field('Filiação','Conferir no original. Leitura ambígua.')
    for alert in quality.warnings(s):field('Atenção',alert)
    if not rows:field('Atenção','Campos ilegíveis. Conferir no original.')
    return '## CNH — resumo para conferência\n\n'+'\n'.join(dict.fromkeys(rows))+'\n\n> Confira os dados no original. A tabela de categorias foi mantida na leitura bruta.\n\n---\n\n'+raw

summaries=[]
for num,part in enumerate(pages if src.suffix.lower()=='.pdf' else frames,1):
    if not part.strip():continue
    try:
        formatted=forms.wrap(summarize(part))
        if formatted.endswith(part) and formatted!=part:
            prefix=formatted[:-len(part)].strip().removesuffix('---').strip()
            prefix=prefix.replace('Campos ilegíveis. Conferir no original.','Não foi possível organizar os campos. Veja a transcrição.')
            summaries.append('### Página '+str(num)+'\n\n'+prefix)
    except Exception:audit.append('Página '+str(num)+' — resumo indisponível. Use a transcrição.')
if helper is None:
    audit=[v.replace('Apple Vision','RapidOCR').replace('Vision','RapidOCR') for v in audit]
    result=result.replace('Leitura alternativa (Apple Vision)','Leitura alternativa (RapidOCR)')
dest.write_text(review.render(sys.argv[1],result,list(dict.fromkeys(audit)),'\n\n'.join(summaries)),encoding='utf8',newline='\n')
