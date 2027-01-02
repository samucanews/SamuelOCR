"""Organização opcional. Nunca chamada pelos conversores de Markdown."""
from dataclasses import dataclass, replace
from pathlib import Path
import ctypes
import hashlib
import json
import os
import re
import shutil
import stat
import sys
import tempfile
import unicodedata

import lote
import pacote
import nomenclatura as names

TITLE = 'SamuelOCR · Organizar arquivos'
MODES = {'copy':'Criar cópias em nova pasta (recomendado)',
         'rename':'Renomear originais', 'undo':'Desfazer renomeação dos selecionados'}
SUPPORTED = set('.pdf .jpg .jpeg .png .webp .bmp .tif .tiff .heic .heif .txt .md .markdown .docx .xlsx .pptx .csv .html .htm .zip .json .xml .epub'.split())


@dataclass(frozen=True)
class Item:
    source: Path
    identity: tuple
    digest: str
    title: str
    record: Path | None = None
    limit: int = names.LIMIT
    office: str = ''
    warning: str = ''
    stage: Path | None = None
    read_from: Path | None = None
    level: str = 'discreto'
    kind: str = ''
    base: str | names.energia.Bundle = ''
    guide: names.guias_iptu.Guide | None = None
    edited: bool = False


def history():
    root = Path(os.environ['LOCALAPPDATA']) if os.name=='nt' else Path.home()/'Library/Application Support'
    return root/'Samuel OCR'/'Renomeações'


def snapshot(path):
    info=path.lstat()
    if not stat.S_ISREG(info.st_mode) or getattr(info,'st_file_attributes',0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise ValueError('Selecione um arquivo regular, sem atalhos.')
    return info.st_dev,info.st_ino,info.st_size,info.st_mtime_ns


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()


def validate(title,limit=names.LIMIT):
    title=unicodedata.normalize('NFC',title.strip())
    if (not 1<=len(title)<=limit or title.startswith('.') or title.endswith('.')
            or re.search(r'[\\/:*?"<>|]',title) or not title.isprintable()
            or re.match(r'(?i)^(?:CON|PRN|AUX|NUL|COM[0-9]|LPT[0-9])(?:\.|$)',title)):
        raise ValueError(f'Use um título válido com até {limit} caracteres, sem extensão ou caminho.')
    return title


def key(path):
    return unicodedata.normalize('NFC',os.path.normcase(str(path)))


def record_for(folder,path,identity):
    # Incluir o identificador do arquivo para não confundir homônimos.
    data=json.dumps([key(path),identity[:2]])
    return folder/(hashlib.sha256(data.encode()).hexdigest()+'.json')


def prepare(files,mode,level,folder,convert,*,scratch=None):
    readings={}
    items,errors=[],[]
    for i,path in enumerate(dict.fromkeys(Path(p).absolute() for p in files),1):
        try:
            if path.suffix.lower() not in SUPPORTED:
                raise ValueError('Formato não suportado.')
            source=path.parent.resolve(strict=True)/path.name
            ident=snapshot(source)
            lote.check(source)
            checksum=digest(source)
            stage=guide=read_from=None
            kind=base=''
            record=None
            limit=names.LIMIT
            office=''
            warning=''
            if mode=='undo':
                record=record_for(folder,source,ident)
                if not record.is_file() or record.is_symlink():
                    raise ValueError('Sem registro de renomeação para este arquivo.')
                data=json.loads(record.read_text(encoding='utf8'))
                old=data['old']
                if (key(source)!=data['new'] or old!=Path(old).name or Path(old).suffix!=source.suffix
                        or tuple(data['identity'])!=ident or checksum!=data['sha256']):
                    raise ValueError('O arquivo ou registro mudou. Não foi possível desfazer.')
                title=Path(old).stem
            else:
                ext=source.suffix.lower()
                fields=''
                if mode=='copy' and scratch is not None:
                    fingerprint=(ext,checksum)
                    stage,read_from=readings.get(fingerprint,(None,source))
                    if stage is None:
                        text=pacote.redact(convert(source),photo=ext in pacote.metadados.IMAGES)
                        if ext not in ('.md','.markdown'):
                            from review import FOOTER
                            text=text.removesuffix('\n\n---\n\n'+FOOTER+'\n')
                        if not text.strip():
                            text='Sem texto legível. Consulte o arquivo original.'
                        stage=scratch/f'{i}.md'
                        stage.write_text(text,encoding='utf8',newline='')
                        readings[fingerprint]=(stage,source)
                    if ext!='.zip':
                        with stage.open(encoding='utf8') as stream:
                            kind,fields=names.classify(stream.read(names.DOC_LIMIT))
                elif ext!='.zip':
                    kind,fields=names.classify(convert(source)[:names.DOC_LIMIT])
                base=names.group_base(kind,fields)
                if isinstance(fields,names.guias_iptu.Guide):
                    guide=fields
                limit=names.title_limit(kind,level)
                title=validate(names.suggest(i,source,level,kind,fields),limit)
                warning=names.warning(kind,level,title)
                if guide and guide.issue and level!='discreto':
                    warning=' ('+guide.issue+')'
                if isinstance(fields,names.AlternativeSheet) and level!='discreto':
                    warning+=' (cabeçalho em leitura alternativa, conferir no original)'
                if isinstance(fields,str) and kind in names.SHEETS and limit>names.LIMIT and title!=kind:
                    office=names.matricula.office(fields)
            if snapshot(source)!=ident:
                raise ValueError('Arquivo alterado durante a leitura.')
            items.append(Item(source,ident,checksum,title,record,limit,office,warning,
                              stage=stage,read_from=read_from,level=level,kind=kind,base=base,guide=guide))
        except Exception as exc:
            errors.append((path,reason(exc)))
    return items,errors


def reason(exc):
    if isinstance(exc,lote.Unavailable):
        return lote.CLOUD
    if isinstance(exc,FileExistsError):
        return 'Nome ou registro já ocupado. Nada substituído.'
    if isinstance(exc,PermissionError):
        return 'Sem permissão na pasta ou no arquivo.'
    if isinstance(exc,ValueError) and type(exc) is ValueError:
        return str(exc)[:140]
    return 'Falha de leitura ou gravação ('+type(exc).__name__+').'


def plan(items,mode,*,stamp=None):
    occupied={}
    result=names.Targets()
    distinguish=set()
    if mode=='copy' and items:
        guides=[x.guide for x in items if x.guide]
        distinguish=names.distinct_guides(guides)
        result.folder_stamp=stamp
        subject=items[0].title
        if len(items)>1:
            group=[(x.kind,x.base,x.title) for x in items]
            report=names.group_report(group,guides,items[0].level)
            subject=Path(report).stem.removeprefix('00 - ').removeprefix('Markdown Inteligente - ')
        result.folder_subject=validate(subject,max(100,items[0].limit))
        result.report_name=f'00 - {subject}.md'
        occupied[None]={names.norm(result.report_name)}
    for item in items:
        src=item.source
        if mode=='undo':
            result.append(src.with_name(item.title+src.suffix))
            continue
        parent=None if mode=='copy' else src.parent
        if parent not in occupied:
            occupied[parent]={names.norm(p.name) for p in parent.iterdir()}
        used=occupied[parent]
        title=validate(item.title,item.limit)
        if item.guide and not item.edited and names.guias_iptu.compact(item.guide.index) in distinguish:
            title=validate(item.guide.title(item.level,distinguish=True),item.limit)
        if mode=='rename' and names.norm(title)==names.norm(src.stem):
            result.append(src)
            continue
        number=1
        while True:
            filename=names.fit(title,item.limit,number,item.office)+src.suffix
            if names.norm(filename) not in used:
                break
            number+=1
        used.add(names.norm(filename))
        result.append(src.with_name(filename))
    if mode=='copy' and items:
        dest=names.batch_folder(items[0].source.parent,result,organized=True)
        result[:]=[dest/p.name for p in result]
    return result


def exclusive_move(src,dst):
    """Operação exclusiva do sistema, inclusive se o destino surgir após a prévia."""
    if os.name=='nt':
        os.rename(src,dst)
        return
    libc=ctypes.CDLL(None,use_errno=True)
    if sys.platform=='darwin':
        # renamex_np com RENAME_EXCL.
        error=libc.renamex_np(os.fsencode(src),os.fsencode(dst),4)
    elif hasattr(libc,'renameat2'):
        error=libc.renameat2(-100,os.fsencode(src),-100,os.fsencode(dst),1)
    else:
        raise OSError('Sistema sem renomeação exclusiva.')
    if error:
        code=ctypes.get_errno()
        raise OSError(code,os.strerror(code))


def check(item):
    if (snapshot(item.source)!=item.identity or digest(item.source)!=item.digest
            or snapshot(item.source)!=item.identity):
        raise ValueError('Arquivo alterado após a prévia.')


def copy_item(item,dst):
    fd,tmp=tempfile.mkstemp(prefix='.samuelocr-',dir=dst.parent)
    try:
        with os.fdopen(fd,'wb') as out,item.source.open('rb') as src:
            shutil.copyfileobj(src,out)
            out.flush()
            os.fsync(out.fileno())
        if digest(Path(tmp))!=item.digest or snapshot(item.source)!=item.identity:
            raise ValueError('Conteúdo alterado durante a cópia.')
        exclusive_move(Path(tmp),dst)
    finally:
        Path(tmp).unlink(missing_ok=True)


def rename_item(item,dst,folder):
    folder.mkdir(parents=True,exist_ok=True,mode=0o700)
    record=record_for(folder,dst,item.identity)
    fd=os.open(record,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    try:
        with os.fdopen(fd,'w',encoding='utf8') as out:
            json.dump(dict(old=item.source.name,new=key(dst),identity=item.identity,sha256=item.digest),out)
            out.flush()
            os.fsync(out.fileno())
        if snapshot(item.source)!=item.identity:
            raise ValueError('Arquivo alterado após a prévia.')
        exclusive_move(item.source,dst)
    except Exception:
        record.unlink(missing_ok=True)
        raise


def publish_copies(items,targets):
    import inteligente
    dest=targets[0].parent
    if dest.parent!=items[0].source.parent or os.path.lexists(dest):
        raise FileExistsError(dest)
    with tempfile.TemporaryDirectory(prefix='.samuelocr-',dir=dest.parent) as tmp:
        draft=Path(tmp)/'lote'
        draft.mkdir(mode=0o700)
        for item,target in zip(items,targets,strict=True):
            if target.parent!=dest or item.source.suffix!=target.suffix or item.stage is None:
                raise ValueError('Destino ou leitura inválida.')
            if snapshot(item.source)!=item.identity:
                raise ValueError('Arquivo alterado após a prévia.')
            copy_item(item,draft/target.name)
        inteligente.organized_report(items,draft,targets)
        exclusive_move(draft,dest)


def apply(items,targets,mode,folder):
    results=[]
    for item,dst in zip(items,targets,strict=True):
        src=item.source
        try:
            if src.parent!=dst.parent or src.suffix!=dst.suffix:
                raise ValueError('Pasta ou extensão diferente da origem.')
            if src==dst:
                results.append((src,'Sem alteração.'))
                continue
            check(item)
            if mode=='rename' and item.record is None:
                rename_item(item,dst,folder)
            elif mode=='undo' and item.record is not None:
                exclusive_move(src,dst)
                try:
                    item.record.unlink()
                except OSError:
                    results.append((src,'Nome restaurado. Registro local mantido.'))
                    continue
            else:
                raise ValueError('Operação inválida.')
            results.append((src,'OK → '+dst.name))
        except Exception as exc:
            results.append((src,reason(exc)))
    return results


def ask(message,options,**kwargs):
    return names.ask(message,options,title=TITLE,**kwargs)


def show(rows):
    for start in range(0,len(rows),6):
        page=rows[start:start+6]
        message='\n'.join(names.safe(src.name)+' · '+names.safe(status) for src,status in page)
        if not ask(message,['Continuar' if start+6<len(rows) else 'Fechar']):
            return False
    return True


def review(items,mode):
    items=list(items)
    start=0
    stamp=None
    while items:
        targets=plan(items,mode,stamp=stamp)
        stamp=targets.folder_stamp
        start=min(start,((len(items)-1)//6)*6)
        end=min(start+6,len(items))
        page=range(start,end)
        several=len({item.source.parent for item in items})>1
        def label(i):
            src=items[i].source
            prefix=names.safe(src.parent.name)+'/' if several else ''
            target=''.join(c if c.isprintable() else ' ' for c in targets[i].name)
            return f'{i+1} · {prefix}{names.safe(src.name)} → {target}{items[i].warning}'
        lines=[label(i) for i in page]
        question=f'{MODES[mode]} · {start+1} a {end} de {len(items)}\n'+'\n'.join(lines)
        if mode=='copy':
            question+=f'\n\nPasta — {targets[0].parent}\nMarkdown Inteligente — {targets.report_name}'
        advance='Próxima página' if end<len(items) else 'Concluir revisão'
        choices=[advance,'Retirar da seleção']
        if mode!='undo':
            choices.append('Editar título')
        if start:
            choices.append('Página anterior')
        action=ask(question,choices)
        if action==advance:
            if end<len(items):
                start=end
                continue
            confirm={'copy':'Criar cópias','rename':'Confirmar renomeação','undo':'Restaurar nomes'}[mode]
            warning=('As cópias incluem todos os dados do arquivo, inclusive GPS e dados pessoais, se houver.'
                     if mode=='copy' else 'Links e referências externas podem parar de funcionar. '
                     'O histórico de renomeação é local. Não mova nem altere os arquivos antes de desfazer.')
            decision=ask(f'{confirm} · {len(items)} arquivo(s)\n{warning}\nNenhum destino será substituído.',
                         [confirm,'Voltar à prévia'] if mode=='copy' else ['Voltar à prévia',confirm])
            if decision==confirm:
                return items,targets
            if decision!='Voltar à prévia':
                return None
            start=0
        elif action=='Página anterior' and start:
            start-=6
        elif action in ('Retirar da seleção','Editar título'):
            selected=ask(action+'\nRetirar da seleção mantém o arquivo intacto.',lines)
            if selected not in lines:
                continue
            i=start+lines.index(selected)
            if action=='Retirar da seleção':
                items.pop(i)
            else:
                title=ask(f'Título sem extensão, até {items[i].limit} caracteres. Evite dados pessoais.',[],edit=items[i].title)
                if title:
                    try:
                        items[i]=replace(items[i],title=validate(title,items[i].limit),office='',edited=True)
                    except ValueError as exc:
                        ask(str(exc),['Voltar à prévia'])
        else:
            return None
    return None


def main(files):
    choice=ask('A nova pasta terá as cópias e um único Markdown Inteligente. '
               'A renomeação muda os caminhos dos originais.',list(MODES.values()))
    mode=next((k for k,v in MODES.items() if choice==v),None)
    if not mode:
        return
    level='discreto'
    if mode!='undo':
        levels={k:v for k,v in names.LEVELS.items() if k!='original'}
        choice=ask('Como sugerir os títulos? Os nomes podem ficar visíveis em pastas compartilhadas.',
                   list(levels.values()))
        level=next((k for k,v in levels.items() if choice==v),None)
        if not level:
            return
    import inteligente
    with tempfile.TemporaryDirectory() as tmp:
        organize(files,mode,level,history(),inteligente.convert,Path(tmp))


def organize(files,mode,level,folder,convert,scratch):
    items,errors=prepare(files,mode,level,folder,convert,scratch=scratch)
    if errors and not show(errors):
        return
    if not items:
        return
    try:
        selection=review(items,mode)
    except (OSError,ValueError) as exc:
        ask(reason(exc),['Fechar'])
        return
    if not selection:
        return
    if mode=='copy':
        # O lote é publicado por inteiro. Uma falha requer apenas um aviso.
        try:
            publish_copies(*selection)
        except Exception as exc:
            ask('Não foi possível concluir a criação das cópias.\n'+reason(exc),['Fechar'])
        return
    show(apply(*selection,mode,folder))


if __name__=='__main__':
    main(sys.argv[1:])
