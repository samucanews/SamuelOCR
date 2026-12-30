import pacote
import separacao
import leitura
from resumo_cnh import summarize
import cnh_cor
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
    # CPF e CNPJ são conferidos por página em review.render.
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
    if abs(angle)==3 and score(angle)>1.2*score(0):
        angle=max(range(-16,17),key=lambda i:score(i/2))/2
    return im.rotate(angle,Image.Resampling.BICUBIC,expand=True,fillcolor="white") if angle and score(angle)>1.3*score(0) else im
def recognize(im,photo=False,segment=False):
    global unit
    unit+=1
    label=scope+' · imagem '+str(unit)+' — '
    start=len(notes)
    try: value=read_image(im,photo,segment)
    except (OSError,subprocess.SubprocessError,ValueError,RuntimeError,IndexError):
        value=''
    if not value.strip():notes.append('Nenhum texto reconhecido. Conferir a imagem original.')
    for msg in notes[start:]:audit.append(label+msg)
    del notes[start:]
    return value

def read_image(im,photo=False,segment=False):
    im=im.convert('RGB')
    im.thumbnail((4500,4500))
    source=im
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
        options=[(t,conf)]
        if conf<70 or len(t)<25:
            options.append(attempt('6'))
        if photo:
            ImageOps.autocontrast(original.convert("L")).save(path)
            options.append(attempt('3'))
        apple_conf=statistics.mean(r['confidence'] for r in rows)*100 if rows else 0
        apple_score=leitura.score(apple,apple_conf)
        if max(apple_score,max(leitura.score(*v) for v in options))<86 and (
                photo or max(source.size)<1100 or leitura.monochrome(source)):
            try:
                leitura.enhance(source).save(path)
                enhanced=attempt('6')
                options.append(enhanced)
                if enhanced[0] and enhanced[0] not in [v[0] for v in options[:-1]]:
                    versions[enhanced[0]]='Tesseract · contraste e nitidez'
            except (OSError,ValueError):
                notes.append('Tratamento complementar indisponível.')
        if segment and leitura.monochrome(source):
            separacao.clean_copy(source).save(path)
            cleaned=attempt('6')
            if cleaned[0] and cleaned[0] not in [v[0] for v in options]:
                versions[cleaned[0]]='Tesseract · contraste local do recorte'
            options.append(cleaned)
        t,conf=max(options,key=lambda v:leitura.score(*v))
        use=bool(apple) and apple_score>=leitura.score(t,conf)
        if not use and t and versions.get(t)=='Tesseract · contraste e nitidez':
            notes.append('Leitura com tratamento complementar de contraste e nitidez.')
        main,other=(apple,t) if use else (t,apple)
        alternatives=set(versions)
        if apple:
            alternatives.add(apple)
        missing=set().union(*(leitura.dates(v) for v in alternatives))-leitura.dates(main)
        if missing:
            notes.append('Datas somente em leituras alternativas — '+', '.join(sorted(missing)[:8])+'. Confira no original.')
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
        try:
            candidates=cnh_cor.recover(im,main)
            if candidates:
                main+=forms.fold('\n'.join('Faixa vermelha · '+n for n in candidates),
                                 'OCR direcionado da CNH · conferir no original')
        except (OSError,ValueError,subprocess.SubprocessError):
            notes.append('OCR direcionado indisponível. Confira o registro no original.')
        try:
            code=cnh_cor.observation(source,main)
            if code:
                main+=forms.fold('Código candidato · '+code,'Recorte das observações da CNH')
        except (OSError,ValueError,subprocess.SubprocessError):
            notes.append('Recorte indisponível. Confira as observações no original.')
        try:
            candidate=cnh_cor.expiry_candidate(source,main)
            if candidate:
                main+=forms.fold('VALIDADE '+candidate,'Recorte da validade da CNH')
        except (OSError,ValueError,subprocess.SubprocessError):
            notes.append('Confira a validade no original.')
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
locations=[]
originals=[]


def split_page(im,number,parts):
    global scope
    boxes=separacao.boxes(im)
    if not boxes:
        return False
    for index,(side,box) in enumerate(boxes,1):
        scope=f'Página original {number} · documento {index} · {side}'
        value=finish(recognize(im.crop(box),segment=True))
        if not value:
            audit.append(scope+' — Sem leitura. Confira a imagem inteira antes de usar.')
        parts.append(value or '> Recorte sem leitura. Confira o original.')
        locations.append(scope)
    scope=f'Página original {number} · visão geral'
    originals.append((number,finish(recognize(im))))
    audit.append(f'Página original {number} — dois possíveis documentos. Confira a separação e a titularidade.')
    return True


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
        # Em PDFs com texto útil, só testar páginas dominadas por uma imagem.
        scan=not text or forms.noisy(text)
        if scan or any(leitura.full_scan(page,obj) for obj in page.get_objects(filter=[pdf.raw.FPDF_PAGEOBJ_IMAGE])):
            try:
                view=page.render(scale=min(300/72,4500/max(page.get_size()))).to_pil().convert('RGB')
            except Exception:
                view=None
            if view is not None and split_page(view,number,pages):
                if text:
                    originals.append((number,text))
                used=True
                page.close()
                continue
        locations.append(scope)
        if not scan:
            view=None
        if scan:
            used=True
            native_before=text
            try:text=recognize(view) if view is not None else ''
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
            compared=False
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
                if not compared and leitura.full_scan(page,obj) and (
                        leitura.transformed(page,obj) or leitura.score(forms.plain(extra))<45):
                    compared=True
                    try:
                        scale=min(300/72,4500/max(page.get_size()))
                        view=page.render(scale=scale).to_pil().convert('RGB')
                        rendered=recognize(view)
                        if rendered and leitura.score(forms.plain(rendered))>leitura.score(forms.plain(extra)):
                            audit.append(scope+' — Leitura da página renderizada selecionada após comparação com a imagem incorporada.')
                            extra=leitura.combine(rendered,extra,'Imagem incorporada original')
                        elif rendered and forms.plain(rendered).strip()!=forms.plain(extra).strip():
                            extra=leitura.combine(extra,rendered,'Página renderizada')
                    except (OSError,ValueError,RuntimeError,pdf.PdfiumError):
                        audit.append(scope+' — Não foi possível comparar a página renderizada.')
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
                photo=ImageOps.exif_transpose(frame)
                if not split_page(photo,i,frames):
                    locations.append(scope)
                    frames.append(finish(recognize(photo,True)) or '> Conferir original.')
            result='\n\n'.join('## Página '+str(i)+'\n\n'+s for i,s in enumerate(frames,1))
if originals:
    parts=pages if src.suffix.lower()=='.pdf' else frames
    result='\n\n'.join(f'## Página {i}\n\n> Origem — {where}\n\n{value}' for i,(where,value) in enumerate(zip(locations,parts),1))
    audit.append('As páginas do relatório são unidades de leitura. A origem indica a página física e a posição.')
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
document=review.render(sys.argv[1],result,list(dict.fromkeys(audit)),'\n\n'.join(summaries))
if originals:
    appendix='## Leituras integrais para conferência\n\n> Podem misturar titulares. Não usar para cruzamentos.\n'
    for number,value in originals:
        if value:
            appendix+=forms.fold(pacote.redact(forms.plain(value)),f'Página original {number} · leitura integral')
    head,footer=document.rsplit('\n---\n',1)
    document=head+'\n'+appendix+'\n---\n'+footer
dest.write_text(document,encoding='utf8',newline='\n')
