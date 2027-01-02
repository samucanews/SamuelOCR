from pathlib import Path
import os,sys,tempfile,subprocess
BASE=Path(__file__).resolve().parent
CORE=BASE/'Recursos'
PY=Path(sys.executable).with_name('python.exe')
def configure():
    os.environ['TESSDATA_PREFIX']=str(BASE/'tessdata')
    os.environ['PATH']=(BASE/'ocr-path.txt').read_text(encoding='utf8')+os.pathsep+os.environ['PATH']
    os.environ['PYTHONUTF8']='1'
def run(cmd):
    subprocess.run(cmd,check=True,stderr=subprocess.PIPE,cwd=BASE,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
def convert(src):
    src=Path(src).resolve(strict=True)
    if not src.is_file():raise ValueError('Selecione um arquivo.')
    with tempfile.TemporaryDirectory() as tmp:
        out=Path(tmp)/'texto.md'
        if src.suffix.lower()=='.zip':
            run([PY,CORE/'inteligente.py','--zip',src,out])
        elif src.suffix.lower() in '.pdf .png .jpg .jpeg .webp .bmp .tif .tiff .heic .heif'.split():
            run([PY,CORE/'engine.py',src,out])
        else:
            run([PY.with_name('markitdown.exe'),src,'-o',out])
            run([PY,CORE/'review.py',src,out])
        return out.read_text(encoding='utf8')
def save(src,body):
    src=Path(src)
    i=1
    while True:
        file=src.with_name(src.stem+('' if i==1 else f' ({i})')+'.md')
        try:
            with file.open('x',encoding='utf8') as f:f.write(body)
            return file
        except FileExistsError:i+=1
def main(mode,files):
    if not files or mode not in ('copy','save','smart','organize'):raise ValueError('Seleção inválida.')
    configure()
    sys.path.insert(0,str(CORE))
    if mode=='organize':
        import organizar
        organizar.main(files)
        return
    import privacidade, nomenclatura, lote
    profile=privacidade.choose(files)
    if profile=='cancelar':
        return
    os.environ['SAMUELOCR_FOTOS']=profile
    os.environ.pop('SAMUELOCR_METADADOS',None)
    if mode=='smart':
        import ctypes
        import inteligente
        output,failed=inteligente.run(files,naming=nomenclatura.preview,prompt=lote.retry)
        if output is None:return
        ctypes.windll.user32.MessageBoxW(None,f'{output}\nFalhas — {failed}','SamuelOCR',64)
        return
    if mode=='save':
        lote.save(files,convert)
        return
    chunks=[]
    for file in files:
        result=convert(file)
        chunks.append(result)
    if chunks:
        import win32clipboard as cb
        cb.OpenClipboard()
        try:
            cb.EmptyClipboard()
            cb.SetClipboardText('\n\n---\n\n'.join(chunks),cb.CF_UNICODETEXT)
        finally:cb.CloseClipboard()
if __name__=='__main__':
    try:main(sys.argv[1],sys.argv[2:])
    except Exception as error:
        import ctypes
        ctypes.windll.user32.MessageBoxW(None,'Falha ao converter. Verifique o arquivo e a instalação.\n'+str(error),'Samuel OCR',16)
        sys.exit(1)
