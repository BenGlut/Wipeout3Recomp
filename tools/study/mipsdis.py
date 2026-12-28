#!/usr/bin/env python3
"""mipsdis.py <program> <start hex> <count> [--base 0x...]: MIPS I disassembler (no GTE names). start = RAM address.
<program> is a PS-X EXE, or an overlay with its load address in --base."""
import os, sys
R=['zero','at','v0','v1','a0','a1','a2','a3','t0','t1','t2','t3','t4','t5','t6','t7','s0','s1','s2','s3','s4','s5','s6','s7','t8','t9','k0','k1','gp','sp','fp','ra']
def s16(x): return x-0x10000 if x&0x8000 else x
def dis(w,pc):
    op=w>>26; rs=(w>>21)&31; rt=(w>>16)&31; rd=(w>>11)&31; sh=(w>>6)&31; fn=w&63; im=w&0xffff
    r=lambda i:'$'+R[i]
    if w==0: return 'nop'
    if op==0:
        t={0x21:'addu',0x23:'subu',0x20:'add',0x22:'sub',0x25:'or',0x24:'and',0x26:'xor',0x27:'nor',0x2a:'slt',0x2b:'sltu'}
        if fn in t: return f'{t[fn]} {r(rd)},{r(rs)},{r(rt)}'
        if fn in(0,2,3): return f'{["sll","","srl","sra"][fn]} {r(rd)},{r(rt)},{sh}'
        if fn in(4,6,7): return f'{ {4:"sllv",6:"srlv",7:"srav"}[fn]} {r(rd)},{r(rt)},{r(rs)}'
        if fn==8: return f'jr {r(rs)}'
        if fn==9: return f'jalr {r(rd)},{r(rs)}'
        if fn in(0x18,0x19,0x1a,0x1b): return f'{ {0x18:"mult",0x19:"multu",0x1a:"div",0x1b:"divu"}[fn]} {r(rs)},{r(rt)}'
        if fn==0x10: return f'mfhi {r(rd)}'
        if fn==0x12: return f'mflo {r(rd)}'
        if fn==0x0c: return 'syscall'
        return f'.word 0x{w:08x}'
    if op==1:
        n={0:'bltz',1:'bgez',16:'bltzal',17:'bgezal'}.get(rt)
        if n: return f'{n} {r(rs)},0x{pc+4+(s16(im)<<2):08x}'
    if op in(2,3):
        return f'{"j" if op==2 else "jal"} 0x{((pc+4)&0xf0000000)|((w&0x3ffffff)<<2):08x}'
    if op in(4,5): return f'{"beq" if op==4 else "bne"} {r(rs)},{r(rt)},0x{pc+4+(s16(im)<<2):08x}'
    if op in(6,7): return f'{"blez" if op==6 else "bgtz"} {r(rs)},0x{pc+4+(s16(im)<<2):08x}'
    ar={8:'addi',9:'addiu',10:'slti',11:'sltiu'}
    if op in ar: return f'{ar[op]} {r(rt)},{r(rs)},{s16(im)}'
    lg={12:'andi',13:'ori',14:'xori'}
    if op in lg: return f'{lg[op]} {r(rt)},{r(rs)},0x{im:x}'
    if op==15: return f'lui {r(rt)},0x{im:x}'
    m={0x20:'lb',0x21:'lh',0x23:'lw',0x24:'lbu',0x25:'lhu',0x28:'sb',0x29:'sh',0x2b:'sw',0x22:'lwl',0x26:'lwr',0x2a:'swl',0x2e:'swr'}
    if op in m: return f'{m[op]} {r(rt)},{s16(im)}({r(rs)})'
    return f'.word 0x{w:08x}'
def main():
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from psxfile import Exe, take_base
    base = take_base(sys.argv)
    if len(sys.argv) < 4: raise SystemExit(__doc__)
    e = Exe(sys.argv[1], base); start = int(sys.argv[2], 16)
    for a in range(start, start + 4 * int(sys.argv[3]), 4):
        k = (a - e.base) // 4
        if 0 <= k < len(e.words): print(f'{a:08x}: {e.words[k]:08x}  {dis(e.words[k], a)}')
if __name__ == '__main__': main()
