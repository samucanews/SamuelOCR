"""Propriedades HEIC via ImageIO do macOS, sem decodificar a imagem."""
from ctypes import CDLL, c_void_p, c_long, c_char_p, c_bool, string_at
import os
import plistlib


def properties(path):
    cf = CDLL('/System/Library/Frameworks/CoreFoundation.framework/CoreFoundation')
    io = CDLL('/System/Library/Frameworks/ImageIO.framework/ImageIO')
    ptr = c_void_p
    owned = []

    def create(func,types,*args):
        func.argtypes = types
        func.restype = ptr
        result = func(*args)
        if not result:
            raise ValueError('Propriedades indisponíveis')
        owned.append(result)
        return result

    cf.CFRelease.argtypes = [ptr]
    cf.CFRelease.restype = None
    try:
        raw = os.fsencode(path.absolute())
        url = create(cf.CFURLCreateFromFileSystemRepresentation,
                     [ptr,c_char_p,c_long,c_bool],None,raw,len(raw),False)
        source = create(io.CGImageSourceCreateWithURL,[ptr,ptr],url,None)
        props = create(io.CGImageSourceCopyPropertiesAtIndex,[ptr,c_long,ptr],source,0,None)
        # kCFPropertyListBinaryFormat_v1_0
        data = create(cf.CFPropertyListCreateData,[ptr,ptr,c_long,c_long,ptr],
                      None,props,200,0,None)
        cf.CFDataGetLength.argtypes = [ptr]
        cf.CFDataGetLength.restype = c_long
        size = cf.CFDataGetLength(data)
        if not 0<size<=4*1024*1024:
            return {}
        cf.CFDataGetBytePtr.argtypes = [ptr]
        cf.CFDataGetBytePtr.restype = ptr
        return plistlib.loads(string_at(cf.CFDataGetBytePtr(data),size))
    finally:
        for obj in reversed(owned):
            cf.CFRelease(obj)
