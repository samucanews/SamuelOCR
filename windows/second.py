import numpy as np
from functools import lru_cache

@lru_cache(maxsize=1)
def reader():
    from rapidocr_onnxruntime import RapidOCR
    return RapidOCR()

def recognize_windows(im):
    data,_=reader()(np.asarray(im)[:,:,::-1].copy())
    rows=[]
    for points,text,score in data or []:
        pts=np.asarray(points)/im.size
        rows.append(dict(text=text,confidence=float(score),x=float(pts[:,0].min()),y=float(pts[:,1].mean()),w=float(np.ptp(pts[:,0])),h=float(np.ptp(pts[:,1]))))
    return rows

def rectangles(im):
    import cv2
    thumb=im.copy()
    thumb.thumbnail((1200,1200))
    gray=np.asarray(thumb.convert('L'))
    edges=cv2.Canny(cv2.GaussianBlur(gray,(5,5),0),50,150)
    contours,_=cv2.findContours(edges,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
    for c in sorted(contours,key=cv2.contourArea,reverse=True)[:6]:
        if cv2.contourArea(c)<.33*gray.size:break
        corners=cv2.approxPolyDP(c,.02*cv2.arcLength(c,True),True)
        if len(corners)!=4 or not cv2.isContourConvex(corners):continue
        p=corners.reshape(4,2).astype(float)
        sums=p.sum(axis=1); dif=p[:,1]-p[:,0]
        ids=[sums.argmin(),dif.argmin(),sums.argmax(),dif.argmax()]
        if len(set(ids))==4:return [(p[ids]/thumb.size).tolist()]
    return []
