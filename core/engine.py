import nomes_veiculares
import vin
import placas
import veiculos
import identificadores_veiculares as auxiliares
import campos_veiculares
import origem_imovel
import tabelas
import listas_ocr
import regioes_ocr
import somatorios
import metadados
import rede
import ocr_reading
import orientacao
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
sum_checks={}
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
    if angle and score(angle)>1.3*score(0):
        return im.rotate(angle,Image.Resampling.BICUBIC,expand=True,fillcolor="white"),angle
    return im,0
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
        # PNG intermediário sem perda. O RapidOCR recebe os pixels diretamente.
        def save_png(image):
            # Uma foto usa o mesmo temporário a cada tentativa. Evitar o
            # custo de compressão, com limite de tamanho e recuo por falta de espaço.
            fast = photo and image.width*image.height*len(image.getbands()) <= 64*1024**2
            try:
                image.save(path,compress_level=0 if fast else 1)
            except OSError as error:
                import errno
                if not fast or error.errno not in (errno.ENOSPC,getattr(errno,'EDQUOT',-1)):
                    raise
                image.save(path,compress_level=1)

        if helper:
            save_png(im)
        if photo:
            original=im
            im=quality.prepare(im,path,helper)
            im,_=deskew(im)
            if helper:
                save_png(im)
        def regions(image):
            try:
                if helper is None:
                    from second import recognize_windows
                    return recognize_windows(image) or []
                return json.loads(subprocess.check_output([helper,path],stderr=subprocess.DEVNULL,timeout=90)) or []
            except Exception:
                notes.append(('Apple Vision' if helper else 'RapidOCR')+' indisponível. Leitura pelo Tesseract.')
                return []

        def grayscale(image):
            gray,tilt=deskew(ImageOps.autocontrast(image.convert('L'),cutoff=1))
            return (quality.local(gray) if photo else gray),tilt

        rows=regions(im)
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
        # Com Vision, aproveitar as regiões antes mesmo do primeiro Tesseract.
        # Nos demais casos reaproveitar a tentativa normal em cinza como sinal.
        angle=0
        first=None
        if photo and not (helper and rows):
            gray,tilt=grayscale(im)
            save_png(gray)
            first=attempt('3',gray,'cinza')
        if photo:
            angle=orientacao.choose(im,rows,first)
            if angle:
                turned=im.rotate(-angle,expand=True)
                turned_rows=[]
                if helper and rows and all('span' in r for r in rows):
                    turned_rows=orientacao.rotate_regions(rows,angle)
                elif rows:
                    if helper:
                        save_png(turned)
                    turned_rows=regions(turned)
                    if len(turned_rows) < len(rows)*.6:
                        angle=None
                        if first is not None and helper:
                            save_png(gray)
                if angle:
                    im,rows=turned,turned_rows
                    same_image=original is source
                    source=source.rotate(-angle,expand=True)
                    original=source if same_image else original.rotate(-angle,expand=True)
                    # A TSV anterior ainda é uma alternativa de auditoria.
                    # As coordenadas dela não valem para recortes na foto girada.
                    if first is not None:
                        options.clear()
                        if first.text:
                            versions[first.text]='Tesseract · antes do giro'
                    first=None
                    notes.append(f'Orientação pelo conteúdo — giro horário de {angle}° na cópia de leitura.')
            if angle is None:
                notes.append('Orientação incerta. Mantida a posição após o EXIF. Confira o original.')
        native=ocr_reading.from_regions('Apple Vision' if helper else 'RapidOCR',rows,im.size,
                                        rotated=bool(angle))
        label='Vision' if helper else native.engine
        primary_text=native.text
        if first is None:
            gray,tilt=grayscale(im)
            save_png(gray)
            first=attempt('3',gray,'cinza')
        if (first.confidence or 0)<70 or len(first.text)<25:
            attempt('6',gray,'cinza')
        if photo:
            save_png(ImageOps.autocontrast(original.convert("L")))
            attempt('3',original,'original com contraste')
        if max(leitura.score(*r.candidate()) for r in [native,*options])<86 and (
                photo or max(source.size)<1100 or leitura.monochrome(source)):
            try:
                enhanced=leitura.enhance(source)
                save_png(enhanced)
                attempt('6',enhanced,'contraste e nitidez')
            except (OSError,ValueError):
                notes.append('Tratamento complementar indisponível.')
        if segment and leitura.monochrome(source):
            cleaned=separacao.clean_copy(source)
            save_png(cleaned)
            attempt('6',cleaned,'contraste local do recorte')
        dark_reading=None
        if photo and not segment:
            theme=leitura.screen_theme(source,[native.text,*[r.text for r in options]])
            if theme:
                notes.append('Provável captura de tela em modo '+theme+'.')
            if theme=='escuro':
                positive=leitura.light_background(source)
                save_png(positive)
                dark_reading=attempt('3',positive,'modo escuro com fundo invertido')
                if any(leitura.technical_signals(r.text)[0]>=3 for r in [native,*options[:-1]]):
                    # Conservar a transcrição e a prioridade dos domínios da tela original.
                    options.pop()
        # A seleção final compara os dois motores e todas as tentativas disponíveis.
        readings=[native,*options]
        candidates=[r.candidate() for r in readings]
        scores=leitura.selection_scores(candidates)
        listing=None
        if (photo or scan_page) and not segment and any(
                listas_ocr.DATE_HINT.search(text) for text,_ in candidates):
            # Usar a largura do Vision somente nesta reconstrução. Os demais
            # leitores preservam os critérios de recorte e de agrupamento atuais.
            if helper and rows and all('span' in row for row in rows):
                readings[0]=ocr_reading.from_regions(native.engine,
                    [dict(row,w=row['span']) for row in rows],im.size,rotated=bool(angle))
            listing=listas_ocr.select(readings,scores)
            if listing and tilt and listing[0] in (0,1):
                # Corrigir apenas as coordenadas, sem repetir o OCR.
                readings[1]=listas_ocr.unskew(first,im.size,tilt)
                if listing[0]==1:
                    aligned=listas_ocr.layout(readings[1])
                    if aligned:
                        listing=(1,aligned)
                    else:
                        readings[1]=first
        if photo and not segment and not listing:
            note=leitura.numeric_note(candidates,scores)
            if note is not None:
                scores[note]=max(scores)+1
                notes.append('Preferência por linhas com valores e anotações. Confira dígitos, separadores e nomes no original.')
        best=max(range(len(options)),key=lambda i:scores[i+1])
        if listing and listing[0]:
            best=listing[0]-1
        selected=options[best]
        t=selected.text
        use=bool(primary_text) and scores[0]>=scores[best+1]
        if listing:
            use=listing[0]==0
        elif angle and not use and orientacao.lost_text(native,selected):
            use=True
            notes.append('Após o giro, a leitura alternativa tem baixa confiança e menor cobertura de palavras.')
        if not use and t and versions.get(t)=='Tesseract · contraste e nitidez':
            notes.append('Leitura com tratamento complementar de contraste e nitidez.')
        main,other=(primary_text,t) if use else (t,primary_text)
        if angle and not listing:
            boundary=orientacao.margin_break(native if use else selected)
            if boundary:
                lines=main.splitlines()
                lines.insert(boundary,'')
                main='\n'.join(lines)
                notes.append('Texto isolado na margem superior antes do primeiro parágrafo. '
                             'Confira se pertence à mesma folha.')
        layout=None
        if photo and not segment and not listing and not angle:
            layout=regioes_ocr.separate(native if use else selected, rows if use else None)
        if photo and not segment and not listing:
            block=layout[0].get(regioes_ocr.MAIN,'') if layout else main
            if check_sum:=somatorios.render(block):
                sum_checks[scope]=check_sum
        if layout:
            blocks,cut=layout
            main=regioes_ocr.render(blocks)+forms.fold(main,
                'Leitura alternativa (original de '+(native.engine if use else selected.engine)+')')
            notes.append('Separação por posição na foto. Confira a origem dos trechos. '
                         'Os números de linha remetem às leituras originais.')
        elif listing:
            raw=main
            main=listas_ocr.render(readings,*listing)
            main+=forms.fold(raw,'Leitura alternativa (original de '+listas_ocr.source(readings[listing[0]])+')')
            notes.append('Lista por posição — preferência pela cobertura das linhas. '
                         'Os originais dos motores podem misturar páginas. '
                         'A numeração dos avisos remete às leituras originais.')
        elif (photo or scan_page) and not segment:
            ordered=[native,*options] if use else [selected,native,*[r for r in options if r is not selected]]
            if dark_reading is not None and all(r is not dark_reading for r in ordered):
                ordered.append(dark_reading)
            table=leitura.comparison_table([r for r in ordered if r.lines])
            if table:
                row_tables[scope]=table
            else:
                try:
                    generic_tables[scope]=tabelas.render([r for r in ordered if r.lines
                        and not (angle and use and r is not native and orientacao.lost_text(native,r))])
                except Exception:
                    notes.append('Tabela indisponível. Confira a transcrição.')
        if not listing:
            alternatives=set(versions)
            if primary_text:
                alternatives.add(primary_text)
            missing=set().union(*(leitura.dates(v) for v in alternatives))-leitura.dates(main)
            if missing:
                notes.append('Datas somente em leituras alternativas — '+', '.join(sorted(missing)[:8])+'. Confira no original.')
            if primary_text and t:
                if layout and cut is not None:
                    alternate=selected if use else regioes_ocr.with_widths(native,rows)
                    other_blocks=regioes_ocr.split_at(alternate,cut)
                    if regioes_ocr.UNKNOWN in other_blocks:
                        notes.append('Trechos da leitura alternativa cruzam a divisão entre protocolos. Confira o original.')
                    for side in (regioes_ocr.LEFT,regioes_ocr.RIGHT):
                        a=regioes_ocr.comparison_text(blocks[side])
                        b=regioes_ocr.comparison_text(other_blocks.get(side,''))
                        if not b:
                            notes.append(side+' — sem alternativa localizada para comparação.')
                            continue
                        if not use:
                            a,b=b,a
                        notes.extend(side+' — '+msg for msg in quality.differences(a,b,label))
                        notes.extend(side+' (linhas do bloco) — '+msg for msg in review.compare(a,b,label))
                else:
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
                    if listing:
                        excerpt=' · '.join(weak)
                    notes.append(f'{name} L{i} · baixa confiança em '+review.quote(excerpt))
        if main:notes.append('Leitura principal por '+(native.engine if use else selected.engine)+'.')
        if photo and not segment and not listing and not layout:
            margin=veiculos.recover_margin(main,((r.engine,r.text) for r in readings))
            if margin:
                restored,engine=margin
                main=restored+forms.fold(main,'Leitura alternativa (original de '+
                                         (native.engine if use else selected.engine)+')')
                notes.append('Cabeçalho recuperado na margem pela leitura de '+engine+
                             '. Nome do comprador, RG e endereço podem estar incompletos. Confira no original.')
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
    metadata=metadados.pdf_fields(doc)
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
        images=[] if scan else list(page.get_objects(filter=[pdf.raw.FPDF_PAGEOBJ_IMAGE]))
        if scan or any(leitura.full_scan(page,obj) for obj in images):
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
            embedded_only=None
            if images and leitura.dense_text(text) and not forms.birth(text):
                large=[obj for obj in images if max(obj.get_px_size())>=450]
                if (len(large)==1 and leitura.full_scan(page,large[0])
                        and not leitura.transformed(page,large[0]) and leitura.covered(page)):
                    embedded_only=large[0]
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
            for obj in images:
                if obj is embedded_only:
                    audit.append(scope+' — Texto embutido com boa cobertura. Imagem de página inteira sem OCR adicional. Confira anotações no original.')
                    continue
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
    metadata=None
    with tempfile.TemporaryDirectory() as folder:
        if src.suffix.lower() in ('.heic','.heif') and helper is None:
            import pillow_heif
            pillow_heif.register_heif_opener()
        elif src.suffix.lower() in ('.heic','.heif'):
            metadata=metadados.heic_fields(src)
            path=Path(folder)/'photo.png'
            subprocess.run(['/usr/bin/sips','-s','format','png',src,'--out',path],check=True,stdout=subprocess.DEVNULL);src=path
        with Image.open(src) as im:
            if metadata is None:
                metadata=metadados.image_fields(im)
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
    if not originals and key in sum_checks:
        blocks.append(sum_checks[key])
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
document=review.render(sys.argv[1],result,list(dict.fromkeys(audit)),'\n\n'.join(summaries),metadata=metadata)
if originals:
    appendix='## Leituras integrais para conferência\n\n> Podem misturar titulares. Não usar para cruzamentos.\n'
    for number,value in originals:
        if value:
            appendix+=forms.fold(pacote.redact(forms.plain(value)),f'Página original {number} · leitura integral')
    head,footer=document.rsplit('\n---\n',1)
    document=head+'\n'+appendix+'\n---\n'+footer
dest.write_text(document,encoding='utf8',newline='\n')
