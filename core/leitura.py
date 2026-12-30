"""Seleção de leituras sem alterar os dígitos reconhecidos."""
from datetime import datetime
import re
from PIL import Image, ImageFilter, ImageOps
import numpy as np
import cpfcheck
import cnhcheck
from quality import norm

FIELDS = re.compile(r'\b(?:NOME|NASCIMENTO|CPF|IDENTIDADE|HABILITACAO|FILIACAO|REGISTRO|VALIDADE|EMISSAO|DETRAN|NACIONALIDADE|PERMISSAO|OBSERVACOES)\b')


def dates(text):
    result=set()
    for value in set(re.findall(r'\b\d{2}/\d{2}/\d{4}\b',text)):
        try:
            datetime.strptime(value,'%d/%m/%Y')
        except ValueError:
            continue
        result.add(value)
    return result


def score(text,confidence=0):
    if not text.strip():
        return -1
    t=norm(text)
    words=set(re.findall(r'\b[A-Z]{4,}\b',t))
    fields=set(FIELDS.findall(t))
    formatted=set(re.findall(r'\b\d{3}\.\d{3}\.\d{3}-\d{2}\b',t))
    cpfs=sum(cpfcheck.valid(v.replace('.','').replace('-','')) for v in formatted)
    numbers=set(re.findall(r'\b\d{11}\b',t))
    # Um dígito compatível melhora a escolha da imagem, sem classificar o campo.
    points=min(24,len(words)) + min(100,max(0,confidence))*min(1,len(words)/8)/5
    return (points + min(10,len(fields))*6 + min(6,len(dates(t)))*8 +
            22*min(cpfs,2) + 10*any(map(cnhcheck.valid,numbers)))


def monochrome(im):
    thumb=im.copy()
    thumb.thumbnail((200,200))
    return np.mean(np.ptp(np.asarray(thumb.convert('RGB')),axis=2))<7


def enhance(im):
    gray=im.convert('L')
    if max(im.size)>=1100 and monochrome(im):
        gray=gray.filter(ImageFilter.GaussianBlur(1))
    gray=ImageOps.autocontrast(gray,cutoff=1)
    if max(im.size)<1000:
        gray=gray.resize((gray.width*3,gray.height*3),Image.Resampling.LANCZOS)
    return gray.filter(ImageFilter.UnsharpMask(2,165,5))


def full_scan(page,obj):
    x,y,right,top=obj.get_bounds()
    width,height=page.get_size()
    return abs((right-x)*(top-y))>=.72*width*height


def transformed(page,obj):
    m=obj.get_matrix()
    return bool(page.get_rotation() or m.a<0 or m.d<0 or abs(m.b)+abs(m.c)>.02*(abs(m.a)+abs(m.d)))


def combine(selected, other, label):
    """Preserva tentativas distintas sem aninhar blocos de detalhes."""
    from forms import fold, plain
    result=selected
    for part in [plain(other),*re.findall(r'~~~~text\n(.*?)\n~~~~',other,re.S)]:
        if part.strip() and part.strip() not in result:
            result+=fold(part,label)
    return result
