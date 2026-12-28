import glob,os,hashlib,zlib,struct
P=os.path.expanduser('~/Documents/GranTurismo2Recomp')
def files(n):
    f=open(glob.glob(f'{P}/ISO/disc{n}/*.bin')[0],'rb')
    def rd(lba,size):
        o=b''
        for i in range((size+2047)//2048): f.seek((lba+i)*2352+24); o+=f.read(2048)
        return o[:size]
    pvd=rd(16,2048); r=pvd[156:190]; l,s=struct.unpack('<I',r[2:6])[0],struct.unpack('<I',r[10:14])[0]; d=rd(l,s); out={}; i=0
    while i<len(d):
        n=d[i]
        if not n: i=(i//2048+1)*2048; continue
        e=d[i:i+n]; nm=e[33:33+e[32]].decode('latin1').split(';')[0]; out[nm]=(struct.unpack('<I',e[2:6])[0],struct.unpack('<I',e[10:14])[0]); i+=n
    return {k:rd(*v) for k,v in out.items() if k.startswith(('SCES','GT2.OVL','SYSTEM'))}, {k:v[1] for k,v in out.items()}
(a,sa),(b,sb)=files(1),files(2); print(sa); print(sb)
def cmp(x,y,t):
    n=min(len(x),len(y)); w=sum(x[i:i+4]!=y[i:i+4] for i in range(0,n,4)); print(t,len(x),len(y),'words different',w,'of',n//4,f'{100*w/(n//4):.2f} %')
xa=a['SCES_023.80'];xb=b['SCES_123.80']; cmp(xa,xb,'EXE')
d=[i for i in range(0x800,len(xa),4) if xa[i:i+4]!=xb[i:i+4]]
if d: print('first',hex(0x80010000+d[0]-0x800),'last',hex(0x80010000+d[-1]-0x800)); [print(hex(0x80010000+i-0x800),xa[i:i+4].hex(),xb[i:i+4].hex()) for i in d[:12]]
oa,ob=a['GT2.OVL'],b['GT2.OVL']; cmp(oa,ob,'OVL file')
def gz(o):
    r=[];i=0
    while (i:=o.find(b'\x1f\x8b\x08',i))>=0:
        try: z=zlib.decompressobj(31); r.append((i,z.decompress(o[i:])))
        except zlib.error: pass
        i+=3
    return r
ga,gb=gz(oa),gz(ob); print('gzip parts',len(ga),len(gb))
for (i,x),(j,y) in zip(ga,gb): cmp(x,y,f'part {i:x}/{j:x}')
