"""Recortes conservadores de duas peças com margens independentes."""
import numpy as np
from PIL import Image, ImageFilter


def boxes(im):
    w,h=im.size
    if min(w,h)<450:
        return []
    sample=im.convert('L')
    sample.thumbnail((420,420))
    ink=np.asarray(sample)<215
    for vertical,a in [(False,ink),(True,ink.T)]:
        height,width=a.shape
        # Não confundir espaços entre linhas ou colunas com dois contornos.
        density=a.mean(axis=0)
        gap=np.flatnonzero(density<.022)
        for run in sorted(np.split(gap,np.flatnonzero(np.diff(gap)>1)+1),key=len,reverse=True):
            if len(run)<.035*width or len(run)>.22*width:
                continue
            lo,hi=run[0],run[-1]+1
            if lo<.27*width or hi>.73*width:
                continue
            sides=(a[:,:lo],a[:,hi:])
            if not all(framed(side) for side in sides):
                continue
            cut=round((int(lo)+int(hi))*(h if vertical else w)/(2*width))
            if vertical:
                return [('superior',(0,0,w,cut)),('inferior',(0,cut,w,h))]
            return [('esquerda',(0,0,cut,h)),('direita',(cut,0,w,h))]
    return []


def framed(a):
    yy,xx=np.nonzero(a)
    if not len(xx):
        return False
    l,r=np.percentile(xx,[1,99]).astype(int)
    t,b=np.percentile(yy,[1,99]).astype(int)
    if r-l<.58*a.shape[1] or b-t<.60*a.shape[0]:
        return False
    inner=a[t:b+1,l:r+1]
    if not .07<inner.mean()<.995:
        return False
    for axis in (0,1):
        profile=inner.mean(axis=axis)
        n=max(2,len(profile)//7)
        if min(profile[:n].max(),profile[-n:].max())<.46:
            return False
    return True


def clean_copy(im):
    gray=im.convert('L')
    smooth=np.asarray(gray.filter(ImageFilter.GaussianBlur(1.25)),dtype=np.int16)
    bg=np.asarray(gray.filter(ImageFilter.GaussianBlur(12)),dtype=np.int16)
    return Image.fromarray(np.where(smooth<bg-24,0,255).astype('uint8'))
