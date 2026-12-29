"""Compile the embedded XP5 effect with the DirectX 9 compiler on Windows."""
import ctypes as c
from pathlib import Path


def compile_effect(source):
    ptr=c.c_void_p
    out=c.POINTER(ptr)
    library=c.WinDLL('d3dx9_43.dll',winmode=0x800)
    create=library.D3DXCreateEffectCompiler
    create.argtypes=[c.c_char_p,c.c_uint,ptr,ptr,c.c_uint,out,out]
    create.restype=c.c_long
    compiler,binary,errors=ptr(),ptr(),ptr()

    def method(obj,index,ret,*args):
        table=c.cast(obj,c.POINTER(c.POINTER(ptr))).contents
        return c.WINFUNCTYPE(ret,ptr,*args)(table[index])

    def check(hr):
        if errors.value:
            message=method(errors,3,c.c_char_p)(errors)
            method(errors,2,c.c_uint)(errors)
            errors.value=None
            if message:
                print(message.decode('ascii','replace'))
        if hr<0:
            raise RuntimeError('DirectX effect failure: %08x'%(hr&0xffffffff))

    try:
        check(create(source,len(source),None,None,0,c.byref(compiler),c.byref(errors)))
        # ID3DXEffectCompiler::CompileEffect, after IUnknown and ID3DXBaseEffect.
        compile_fx=method(compiler,59,c.c_long,c.c_uint,out,out)
        check(compile_fx(compiler,0,c.byref(binary),c.byref(errors)))
        size=method(binary,4,c.c_uint)(binary)
        if not size:
            raise ValueError('Empty compiled effect')
        print('D3DX9 effect compiled:',size,'bytes')
    finally:
        for obj in (binary,compiler):
            if obj.value:
                method(obj,2,c.c_uint)(obj)


if __name__=='__main__':
    compile_effect(Path(__file__).with_name('Skyline.cgfx').read_bytes())
