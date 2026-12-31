import nomes_veiculares
import vin
import placas
import identificadores_veiculares as auxiliares
import campos_veiculares
import origem_imovel
import tabelas
import rede
import ocr_reading
import pacote
import separacao
import leitura
from resumo_cnh import summarize
import cnh_cor
import review
import forms
import quality
from pathlib import Path
import sys,subprocess,tempfile,json,re,datetime,os
import pypdfium2 as pdf
from PIL import Image,ImageOps,ImageSequence
src,dest=map(Path,sys.argv[1:])
helper=Path(__file__).with_name('vision') if sys.platform=='darwin' else None
generic_tables={}
row_tables={}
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
def recognize(im,photo=False,segment=False,scan_page=False):
    global unit
    unit+=1
    label=scope+' · imagem '+str(unit)+' — '
    start=len(notes)
    try: value=read_image(im,photo,segment,scan_page)
    except (OSError,subprocess.SubprocessError,ValueError,RuntimeError,IndexError):
        value=''
    if not value.strip():notes.append('Nenhum texto reconhecido. Conferir a imagem original.')
    for msg in notes[start:]:audit.append(label+msg)
    del notes[start:]
    return value

def read_image(im,photo=False,segment=False,scan_page=False):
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
        native=ocr_reading.from_regions('Apple Vision' if helper else 'RapidOCR',rows or [],im.size)
        label='Vision' if helper else native.engine
        primary_text=native.text
        gray=deskew(ImageOps.autocontrast(im.convert('L'),cutoff=1))
        if photo: gray=quality.local(gray)
        gray.save(path)
        versions={}
        options=[]
        def attempt(mode,image,variant):
            try:
                data=subprocess.check_output(['tesseract',path,'stdout','-l','por+eng','--psm',mode,'tsv'],timeout=120,encoding='utf8')
                reading=ocr_reading.from_tsv(data,'PSM '+mode+' · '+variant,image.size)
            except (OSError,ValueError,subprocess.SubprocessError):
                notes.append('Falha em uma tentativa do Tesseract.')
                reading=ocr_reading.from_tsv('',variant,image.size)
            options.append(reading)
            answer=reading.text
            if answer:
                tag='Tesseract '+mode+' · tentativa '+str(len(versions)+1)
                if variant in ('contraste e nitidez','contraste local do recorte'):
                    versions.setdefault(answer,'Tesseract · '+variant)
                else:
                    versions[answer]=tag
            return reading
        first=attempt('3',gray,'cinza')
        if (first.confidence or 0)<70 or len(first.text)<25:
            attempt('6',gray,'cinza')
        if photo:
            ImageOps.autocontrast(original.convert("L")).save(path)
            attempt('3',original,'original com contraste')
        if max(leitura.score(*r.candidate()) for r in [native,*options])<86 and (
                photo or max(source.size)<1100 or leitura.monochrome(source)):
            try:
                enhanced=leitura.enhance(source)
                enhanced.save(path)
                attempt('6',enhanced,'contraste e nitidez')
            except (OSError,ValueError):
                notes.append('Tratamento complementar indisponível.')
        if segment and leitura.monochrome(source):
            cleaned=separacao.clean_copy(source)
            cleaned.save(path)
            attempt('6',cleaned,'contraste local do recorte')
        dark_reading=None
        if photo and not segment:
            theme=leitura.screen_theme(source,[native.text,*[r.text for r in options]])
            if theme:
                notes.append('Provável captura de tela em modo '+theme+'.')
            if theme=='escuro':
                positive=leitura.light_background(source)
                positive.save(path)
                dark_reading=attempt('3',positive,'modo escuro com fundo invertido')
                if any(leitura.technical_signals(r.text)[0]>=3 for r in [native,*options[:-1]]):
                    # Conservar a transcrição e a prioridade dos domínios da tela original.
                    options.pop()
        # A seleção final compara os dois motores e todas as tentativas disponíveis.
        scores=leitura.selection_scores([r.candidate() for r in [native,*options]])
        best=max(range(len(options)),key=lambda i:scores[i+1])
        selected=options[best]
        t=selected.text
        use=bool(primary_text) and scores[0]>=scores[best+1]
        if not use and t and versions.get(t)=='Tesseract · contraste e nitidez':
            notes.append('Leitura com tratamento complementar de contraste e nitidez.')
        main,other=(primary_text,t) if use else (t,primary_text)
        if (photo or scan_page) and not segment:
            ordered=[native,*options] if use else [selected,native,*[r for r in options if r is not selected]]
            if dark_reading is not None and all(r is not dark_reading for r in ordered):
                ordered.append(dark_reading)
            table=leitura.comparison_table([r for r in ordered if r.lines])
            if table:
                row_tables[scope]=table
            else:
                try:
                    generic_tables[scope]=tabelas.render([r for r in ordered if r.lines])
                except Exception:
                    notes.append('Tabela indisponível. Confira a transcrição.')
        alternatives=set(versions)
        if primary_text:
            alternatives.add(primary_text)
        missing=set().union(*(leitura.dates(v) for v in alternatives))-leitura.dates(main)
        if missing:
            notes.append('Datas somente em leituras alternativas — '+', '.join(sorted(missing)[:8])+'. Confira no original.')
        if primary_text and t:
            notes.extend(review.compare(primary_text,t,label))
            notes.extend(quality.differences(primary_text,t,label))
        else:notes.append('Comparação entre os dois mecanismos indisponível.')
        for reading in ([native] if use else [native,selected]):
            for i,line in enumerate(reading.lines,1):
                weak=[f.text for f in line if f.confidence is not None and f.confidence<50
                      and (reading is native or len(review.clean(f.text))>=3)]
                if weak:
                    name=label if reading is native else reading.engine
                    excerpt=reading.line_text(line) if reading is native else ' '.join(weak)
                    notes.append(f'{name} L{i} · baixa confiança em '+review.quote(excerpt))
        if main:notes.append('Leitura principal por '+(native.engine if use else selected.engine)+'.')
        if other and other.strip()!=main.strip():
            main+=forms.fold(other,'Leitura alternativa ('+(selected.engine if use else native.engine)+')')
        for version,tag in versions.items():
            if version!=t and version!=primary_text:main+=forms.fold(version,tag)
        if not main.strip():return ''
        for reading in [native, *options]:
            fields = list(origem_imovel.positional(reading))
            if fields:
                main += forms.fold('\n'.join(fields), 'Colunas da ficha · '+reading.engine+' · '+reading.variant)
        try:
            images = [(native,im),(first,gray)]
            main+=campos_veiculares.recover(main,images,folder,helper)
            main+=vin.recover(main,images,folder,helper)
            main+=placas.recover(main,images,folder,helper)
            main+=auxiliares.recover(main,images,folder,helper)
            main+=nomes_veiculares.recover(main,images,folder,helper)
        except (OSError,ValueError,RuntimeError,subprocess.SubprocessError):
            notes.append('Releitura veicular indisponível. Confira os campos no original.')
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
            try:text=recognize(view,scan_page=True) if view is not None else ''
            except Exception:
                text=''
                audit.append(scope+' — não foi possível ler a página. Confira o original.')
            if native_before:text+=forms.fold(native_before,"Texto embutido no PDF")
        else:
            if layout:
                try:
                    sheet=layout.pages[number-1]
                    text=forms.spatial_text(sheet,text,notes)
                    try:
                        generic_tables[scope]=tabelas.render([tabelas.pdf_reading(sheet)])
                    finally:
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
    key='Página '+str(num)
    table=row_tables.get(key) if not originals else None
    network=rede.lines(part.strip(),bool(table))
    blocks=[table] if table else []
    if not originals and not table and generic_tables.get(key):
        blocks.append(generic_tables[key])
    if network:
        blocks.append('## Dados de rede por linha de transcrição\n\n'+'\n'.join(network))
    if blocks:
        summaries.append('### '+key+'\n\n'+'\n\n'.join(blocks))
    if table:
        continue
    if not part.strip():continue
    try:
        formatted=forms.wrap(summarize(part))
        if formatted.endswith(part) and formatted!=part:
            prefix=formatted[:-len(part)].strip().removesuffix('---').strip()
            prefix=prefix.replace('Campos ilegíveis. Conferir no original.','Não foi possível organizar os campos. Veja a transcrição.')
            if blocks:
                summaries[-1]+='\n\n'+prefix
            else:
                summaries.append('### Página '+str(num)+'\n\n'+prefix)
    except Exception:audit.append('Página '+str(num)+' — resumo indisponível. Use a transcrição.')
document=review.render(sys.argv[1],result,list(dict.fromkeys(audit)),'\n\n'.join(summaries))
if originals:
    appendix='## Leituras integrais para conferência\n\n> Podem misturar titulares. Não usar para cruzamentos.\n'
    for number,value in originals:
        if value:
            appendix+=forms.fold(pacote.redact(forms.plain(value)),f'Página original {number} · leitura integral')
    head,footer=document.rsplit('\n---\n',1)
    document=head+'\n'+appendix+'\n---\n'+footer
dest.write_text(document,encoding='utf8',newline='\n')
