import sys,os,re,struct,zlib,glob
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import mmv3_iso as iso
binp=sorted(glob.glob(os.path.expanduser('~/Documents/MicroMachinesV3_Recomp/ISO/**/*.bin'),recursive=True),key=os.path.getsize)[-1]
def tims(b):
    out=[];i=b.find(b'\x10\0\0\0')
    while i>=0:
        try:
            fl=struct.unpack_from('<I',b,i+4)[0];ok=(fl&~0xB)==0 and (fl&3)<3
            if ok:
                p=i+8;c=0
                if fl&8:
                    n,x,y,w,h=struct.unpack_from('<IHHHH',b,p);ok=n==12+w*h*2 and w in(16,256) and 0<h<=256 and x<1024 and y<512;p+=n
                if ok:
                    n,x,y,w,h=struct.unpack_from('<IHHHH',b,p);ok=0<w<=1024 and 0<h<=512 and n==12+w*h*2 and x+w<=1024 and y+h<=512 and p+n<=len(b)
                    if ok: out.append((i,fl&3,w*{0:4,1:2,2:1}[fl&3],h,zlib.crc32(b[p+12:p+n])))
        except struct.error: pass
        i=b.find(b'\x10\0\0\0',i+1)
    return out
with open(binp,'rb') as f:
    r=iso.data(f,16)[156:190];files=[];iso.parse_dir(f,struct.unpack('<I',r[2:6])[0],struct.unpack('<I',r[10:14])[0],'',files)
    dat=set();other={}
    for name,lba,size in files:
        if size>60_000_000 or re.search(r'\.(STR|XA|DA)$',name): continue
        n=(size+2047)//2048;raw=iso.rd(f,lba,n);b=b''.join(raw[k*2352+24:k*2352+2072] for k in range(n))[:size]
        t=tims(b)
        if name.endswith('.DAT'): dat|={x[4] for x in t}
        elif t: other[name]=(size,t)
print('plain TIM pictures in .DAT files:',len(dat))
allo=set()
for n,(s,t) in sorted(other.items()):
    u={x[4] for x in t};allo|=u;print(f'{n:44} {s:9} pictures {len(u):4}  not in a .DAT {len(u-dat):4}  pixels {sum(x[2]*x[3] for x in t if x[4] not in dat)}')
print('different pictures outside .DAT:',len(allo),' not found in any .DAT:',len(allo-dat))
