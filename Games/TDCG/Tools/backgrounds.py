"""Build independent XP5 slots with one generated Skyline script per map."""
from io import BytesIO
from struct import pack
from PIL import Image,ImageOps
from gate import check
import argparse
from hashlib import sha256
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_STORED
from build import CREDIT, GAME, ROOT, OUT, FOCUS, STAGE


def icon(png):
    with Image.open(png) as image:
        rgb=ImageOps.fit(image.convert('RGB'),(128,128),Image.Resampling.LANCZOS)
    # PSD v1. The menu expects one named layer and an opaque alpha plane.
    def section(payload):
        return pack('>I',len(payload))+payload

    planes=[ch.tobytes() for ch in rgb.split()]+[bytes([255])*(128*128)]
    header=pack('>4sH6xHIIHHII',b'8BPS',1,4,128,128,8,3,0,0)
    bounds=pack('>4iH',0,0,128,128,4)
    channels=b''.join(pack('>hI',i,len(plane)+2)
                      for i,plane in zip((0,1,2,-1),planes))
    blend=pack('>4s4s4B',b'8BIM',b'norm',255,0,0,0)
    extra=section(pack('>II',0,0)+b'\x0abackground\0')
    raw=pack('>H',0)
    # A negative layer count identifies the merged transparency channel.
    layer=pack('>h',-1)+bounds+channels+blend+extra+b''.join(raw+x for x in planes)
    masks=section(section(layer)+section(b''))
    data=header+masks+raw+b''.join(planes)
    with Image.open(BytesIO(data)) as check_image:
        assert check_image.format=='PSD' and check_image.convert('RGB').tobytes()==rgb.tobytes()
    return data


def main():
    if not __debug__:
        raise RuntimeError('Assertions required')
    parser=argparse.ArgumentParser()
    parser.add_argument('packer', type=Path, help='Local PackBackground.exe')
    args=parser.parse_args()
    folder=STAGE/'preview'
    records={name:check(name,OUT/('Skyline_'+name+'.tso'),folder) for name in FOCUS}
    if len({m['scale'] for m in records.values()})!=1: raise ValueError('Mixed scales')
    target=OUT.parent/'SkylineBoxing-XP5-Standalone-1.0.5.zip'
    if any('gridCover' in m for m in records.values()):
        raise ValueError('Obsolete floor-only export. Rebuild all sets with --grid-cover.')
    layouts={'mapLiftXP5' in m for m in records.values()}
    if len(layouts)!=1: raise ValueError('Mixed floor layouts')
    if True in layouts:
        from grid_coverage import coverage
        for name,m in records.items():
            coverage(name,OUT/('Skyline_'+name+'.tso'),m['scale'])
        target=OUT.parent/'SkylineBoxing-XP5-WholeMapLift-test.zip'
    with TemporaryDirectory(dir=OUT.parent) as tmp:
        files={'SkylineBoxing-XP5-README.md':GAME/'Standalone.md',
               'SkylineBoxing-XP5-LICENSE.txt':ROOT/'LICENSE'}
        if True in layouts:
            files['SkylineBoxing-XP5-README.md']=GAME/'GridCover.md'
        for name in FOCUS:
            model=OUT/('Skyline_'+name+'.tso')
            sidecar=model.with_suffix('.json')
            meta=records[name]
            src=ROOT/'Common/Models/GLB'/('Skyline_'+name+'.glb')
            assert meta['project']==CREDIT and meta['sha256']==sha256(src.read_bytes()).hexdigest()
            assert meta['tsoSHA256']==sha256(model.read_bytes()).hexdigest()
            tah=Path(tmp)/('SkylineBoxing_'+name+'.tah')
            psd=Path(tmp)/(name+'.psd')
            psd.write_bytes(icon(folder/(name+'.png')))
            run([args.packer.resolve(),model,tah,psd],check=True)
            files['arcs/'+tah.name]=tah
            files['SkylineBoxing-XP5-Sources/'+sidecar.name]=sidecar
        partial=Path(tmp)/'backgrounds.zip'
        with ZipFile(partial,'w',compression=ZIP_STORED) as archive:
            for key,path in files.items():
                archive.write(path,key)
        with ZipFile(partial) as archive:
            assert len(archive.namelist())==8 and archive.testzip() is None
            for key,path in files.items():
                assert archive.read(key)==path.read_bytes()
        partial.replace(target)
    print('XP5 background ZIP verified',target,sha256(target.read_bytes()).hexdigest())


if __name__=='__main__':
    main()
