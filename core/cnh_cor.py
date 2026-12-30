"""Segunda leitura local de faixas vermelhas de uma CNH já classificada."""
import io
import subprocess
import numpy as np
from PIL import Image, ImageOps
import modelo_cnh
import cnhcheck


def groups(indices, gap):
    if indices.size:
        for run in np.split(indices,np.flatnonzero(np.diff(indices)>gap)+1):
            yield int(run[0]),int(run[-1])+1


def bands(im):
    r,g,b=im.convert('RGB').split()
    red=np.asarray(r,dtype=np.int16)-np.maximum(np.asarray(g),np.asarray(b))
    mask=red>25
    boxes=[]
    # Janelas sobrepostas para separar a fotografia e a faixa dos números.
    for i in range(7):
        left=im.width*i//10
        area=mask[:,left:im.width*(i+4)//10]
        for y,end in groups(np.flatnonzero(area.sum(1)>7),3):
            h=end-y
            if not 7<=h<=im.height*.09:
                continue
            for x,right in groups(np.flatnonzero(area[y:end].sum(0)>=max(2,h//9)),max(3,h//2)):
                ratio=(right-x)/h
                if not 5.5<=ratio<=13 or x==0 or right==area.shape[1]:
                    continue
                a,b=left+x,left+right
                if any(abs(a-u)<h and abs(y-v)<h//2 for _,u,v,_,_ in boxes):
                    continue
                boxes.append((abs(ratio-8.5),a,y,b,end))
    for _,a,y,b,end in sorted(boxes)[:4]:
        pad=max(3,(end-y)//4)
        yield g.crop((max(0,a-pad),max(0,y-pad),b+pad,end+pad))


def digits(crop):
    out=io.BytesIO()
    scaled=crop.resize((round(100*crop.width/crop.height),100),Image.Resampling.LANCZOS)
    ImageOps.expand(scaled,20,255).save(out,format='PNG')
    result=subprocess.check_output(['tesseract','stdin','stdout','-l','eng','--psm','7',
                                    '-c','tessedit_char_whitelist=0123456789'],
                                   input=out.getvalue(),stderr=subprocess.DEVNULL,timeout=5)
    return ''.join(result.decode().split())


def recover(im, text):
    main=text.split('<details>')[0]
    model=modelo_cnh.classify(main)
    if not model or model[0] not in (modelo_cnh.CURRENT,'2006 a 2016','2017 a maio de 2022'):
        return []
    for alt in text.split('<details>')[1:]:
        other=modelo_cnh.classify(alt.split('</details>')[0])
        if other and other[1]!='Baixa' and other[0]!=model[0]:
            return []
    if any(cnhcheck.valid(n) for n in cnhcheck.numbers(main)):
        return []
    found=[]
    for crop in bands(im):
        for threshold in np.percentile(np.asarray(crop),[27,28]):
            n=digits(crop.point(lambda value: 255 if value>threshold else 0))
            if cnhcheck.valid(n) and n not in found:
                found.append(n)
    return found


def observation(im,text):
    """Primeira letra no quadro clássico. Não deduz os demais códigos."""
    import habilitacao
    from quality import norm
    main=text.split('<details>')[0]
    model=modelo_cnh.classify(main)
    if not model or model[0] not in ('2006 a 2016','2017 a maio de 2022'):
        return ''
    if norm(main).replace('OBSERVAGOES','OBSERVACOES').count('OBSERVACOES')!=1 or any(habilitacao.observed(main)):
        return ''
    if not .63<=im.width/im.height<=.80:
        return ''
    # Normalizar pela largura. Buscar as bordas longas do quadro de observações.
    gray=im.convert('L').resize((1030,round(1030*im.height/im.width)),Image.Resampling.LANCZOS)
    mask=np.asarray(gray)<105
    h=gray.height
    start=int(.49*h)
    score=mask[start:int(.57*h),340:927].sum(axis=1)
    if score.max()<240:
        return ''
    y=start+int(score.argmax())
    edges=np.flatnonzero(mask[y+8:y+110,165:252].sum(axis=0)>=80)
    if not edges.size or np.ptp(edges)>6:
        return ''
    x=166+int(edges[-1])
    # Não isolar o início de uma palavra ou de EAR.
    if mask[y+10:y+46,x+25:x+37].sum()>12:
        return ''
    crop=gray.crop((x,y+10,x+25,y+46))
    ink=np.asarray(crop)<110
    if not 45<=ink.sum()<=390 or (ink.sum(1)>2).sum()<10:
        return ''
    readings=[]
    for level in (105,135):
        tile=ImageOps.expand(crop.point(lambda p:255 if p>level else 0),5,255).resize((140,184))
        buf=io.BytesIO()
        tile.save(buf,format='PNG')
        result=subprocess.check_output(['tesseract','stdin','stdout','-l','eng','--psm','13',
            '-c','tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ'],input=buf.getvalue(),
            stderr=subprocess.DEVNULL,timeout=5).decode().strip()
        if len(result)!=1 or result not in habilitacao.CODES:
            return ''
        readings.append(result)
    return readings[0] if readings[0]==readings[1] else ''


def expiry_candidate(im,text):
    """Recorte apenas quando a validade principal do modelo clássico é impossível."""
    import validade
    main=text.split('<details>')[0]
    model=modelo_cnh.classify(main)
    if not model or model[0] not in ('2006 a 2016','2017 a maio de 2022'):
        return ''
    values=list(validade.extract(main,True))
    w,h=im.size
    if len(values)!=1 or validade.parse(values[0]) or not .63<=w/h<=.80:
        return ''
    rgb=im.convert('RGB')
    area=rgb.crop((int(.51*w),int(.42*h),int(.70*w),int(.50*h)))
    r,g,b=np.asarray(area,dtype=np.int16).transpose(2,0,1)
    y,x=np.where(r-np.maximum(g,b)>25)
    if x.size<60 or not .10*w<np.ptp(x)<.19*w or not .006*h<np.ptp(y)<.035*h:
        return ''
    crop=area.getchannel('G').crop((x.min()-2,y.min()-2,x.max()+3,y.max()+3))
    candidates=set()
    for threshold in (100,120,140,160,180):
        tile=crop.point(lambda p:255 if p>threshold else 0)
        buf=io.BytesIO()
        ImageOps.expand(tile.resize((tile.width*4,tile.height*4)),20,255).save(buf,format='PNG')
        value=subprocess.check_output(['tesseract','stdin','stdout','-l','eng','--psm','7',
            '-c','tessedit_char_whitelist=0123456789/'],input=buf.getvalue(),
            stderr=subprocess.DEVNULL,timeout=5).decode().strip()
        if len(value)==10 and validade.parse(value):
            candidates.add(value)
    return candidates.pop() if len(candidates)==1 else ''
