"""Check the emitted subset of TBN instructions with simulated host calls.
This is a regression test for our ABI assumptions, not an XP5 interpreter.
"""
from pathlib import Path
from struct import unpack
import sys


def inspect(blob,key):
    w=unpack('<%dI'%(len(blob)//4),blob)
    assert w[:9]==(0x42424242,0x3f800000,len(w),1,8,0,0,0,9)
    stack=[]
    pc=w[8]
    calls=[]
    stage,model=object(),object()
    regs={}
    literals={0x107d0:'path',0x1a7d0:'address',0x12bd0:'i1',0x10fd0:'f0'}
    for _ in range(64):
        op=w[pc]
        pc+=1
        if op==0x103d1:
            stack.append(w[pc])
            pc+=1
        elif op==0x11fd0:
            assert pc<w[pc]<len(w)
            pc=w[pc]
        elif op in literals:
            regs[literals[op]]=w[pc]
            pc+=1
        elif op==0x0c010390:
            start=4*regs['path']
            assert 4*pc<start<len(blob)
            assert blob[start:].split(b'\0',1)[0]==('data/bgmodel/'+key+'.tso').encode()
            regs['i0']=model
            calls.append('load')
        elif op==0x10b80:
            stack.append(regs['i0'])
        elif op==0x20b81:
            regs['i1']=stack.pop()
        elif op==0x50ba0:
            assert regs['address']==0x80000098
            regs['i0']=stage
        elif op&0xff00ffff==0x14000390:
            assert regs['i0'] is stage
            command=(op>>16)&255
            calls.append((command,regs['f0' if command in (6,18) else 'i1']))
        elif op==0x11f81:
            assert stack==[0] and pc<regs['path']
            assert calls==['load',(7,model),(8,0),(6,0),(18,0x3f800000),(17,1)]
            assert blob.count(b'.tso')==1 and b'potion-boxing/BoxingArenaModels' in blob
            return
        else:
            raise AssertionError(hex(op))
    raise AssertionError('Missing return')


if __name__=='__main__':
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit('python test_standalone.py <directory of extracted TBNs>')
    slots={'N861SKYA':'SKYBOXA1','N864SKYN':'SKYBOXN1','N862SKYT':'SKYBOXT1','N863SKYW':'SKYBOXW1'}
    slots.update({f'N{870+i}SKYR':f'SKYRP{i:03d}' for i in range(1,18)})
    for slot,key in slots.items():
        blob=(Path(sys.argv[1])/(slot+'_Z00.tbn')).read_bytes()
        inspect(blob,key)
        for bad in (blob.replace(key.encode(),b'BADMODEL'),blob[:-4],blob.replace(b'.tso',b'.tmo')):
            try:
                inspect(bad,key)
            except AssertionError:
                continue
            raise AssertionError('Accepted corrupted script')
        print(key,'simulated host pass')
