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
    # PSD v1, three planar channels, raw composite, no layers.
    header=pack('>4sH6xHIIHHIIIH',b'8BPS',1,3,128,128,8,3,0,0,0,0)
    data=header+b''.join(channel.tobytes() for channel in rgb.split())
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
    target=OUT.parent/'SkylineBoxing-XP5-Standalone-1.0.1-menu-test.zip'
    with TemporaryDirectory(dir=OUT.parent) as tmp:
        files={'SkylineBoxing-XP5-README.md':GAME/'Standalone.md',
               'SkylineBoxing-XP5-LICENSE.txt':ROOT/'LICENSE'}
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
