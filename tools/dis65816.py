"""65816 disassembler for LoROM images. Flags m/x can come from an exec-coverage dump (emu trace) or be tracked
heuristically through REP/SEP. Usage: python3 dis65816.py rom.sfc 01:8DCA [count] [--m8|--m16] [--x8|--x16] [--cov file.npy]"""
import sys
OPS = {}
def _o(code, mn, mode): OPS[code]=(mn,mode)
_tbl = """
00 BRK imm8;01 ORA (dp,x);02 COP imm8;03 ORA sr,s;04 TSB dp;05 ORA dp;06 ASL dp;07 ORA [dp];08 PHP imp;09 ORA immm;0A ASL acc;0B PHD imp;0C TSB abs;0D ORA abs;0E ASL abs;0F ORA long
10 BPL rel;11 ORA (dp),y;12 ORA (dp);13 ORA (sr,s),y;14 TRB dp;15 ORA dp,x;16 ASL dp,x;17 ORA [dp],y;18 CLC imp;19 ORA abs,y;1A INC acc;1B TCS imp;1C TRB abs;1D ORA abs,x;1E ASL abs,x;1F ORA long,x
20 JSR abs;21 AND (dp,x);22 JSL long;23 AND sr,s;24 BIT dp;25 AND dp;26 ROL dp;27 AND [dp];28 PLP imp;29 AND immm;2A ROL acc;2B PLD imp;2C BIT abs;2D AND abs;2E ROL abs;2F AND long
30 BMI rel;31 AND (dp),y;32 AND (dp);33 AND (sr,s),y;34 BIT dp,x;35 AND dp,x;36 ROL dp,x;37 AND [dp],y;38 SEC imp;39 AND abs,y;3A DEC acc;3B TSC imp;3C BIT abs,x;3D AND abs,x;3E ROL abs,x;3F AND long,x
40 RTI imp;41 EOR (dp,x);42 WDM imm8;43 EOR sr,s;44 MVP mv;45 EOR dp;46 LSR dp;47 EOR [dp];48 PHA imp;49 EOR immm;4A LSR acc;4B PHK imp;4C JMP abs;4D EOR abs;4E LSR abs;4F EOR long
50 BVC rel;51 EOR (dp),y;52 EOR (dp);53 EOR (sr,s),y;54 MVN mv;55 EOR dp,x;56 LSR dp,x;57 EOR [dp],y;58 CLI imp;59 EOR abs,y;5A PHY imp;5B TCD imp;5C JML long;5D EOR abs,x;5E LSR abs,x;5F EOR long,x
60 RTS imp;61 ADC (dp,x);62 PER rell;63 ADC sr,s;64 STZ dp;65 ADC dp;66 ROR dp;67 ADC [dp];68 PLA imp;69 ADC immm;6A ROR acc;6B RTL imp;6C JMP (abs);6D ADC abs;6E ROR abs;6F ADC long
70 BVS rel;71 ADC (dp),y;72 ADC (dp);73 ADC (sr,s),y;74 STZ dp,x;75 ADC dp,x;76 ROR dp,x;77 ADC [dp],y;78 SEI imp;79 ADC abs,y;7A PLY imp;7B TDC imp;7C JMP (abs,x);7D ADC abs,x;7E ROR abs,x;7F ADC long,x
80 BRA rel;81 STA (dp,x);82 BRL rell;83 STA sr,s;84 STY dp;85 STA dp;86 STX dp;87 STA [dp];88 DEY imp;89 BIT immm;8A TXA imp;8B PHB imp;8C STY abs;8D STA abs;8E STX abs;8F STA long
90 BCC rel;91 STA (dp),y;92 STA (dp);93 STA (sr,s),y;94 STY dp,x;95 STA dp,x;96 STX dp,y;97 STA [dp],y;98 TYA imp;99 STA abs,y;9A TXS imp;9B TXY imp;9C STZ abs;9D STA abs,x;9E STZ abs,x;9F STA long,x
A0 LDY immx;A1 LDA (dp,x);A2 LDX immx;A3 LDA sr,s;A4 LDY dp;A5 LDA dp;A6 LDX dp;A7 LDA [dp];A8 TAY imp;A9 LDA immm;AA TAX imp;AB PLB imp;AC LDY abs;AD LDA abs;AE LDX abs;AF LDA long
B0 BCS rel;B1 LDA (dp),y;B2 LDA (dp);B3 LDA (sr,s),y;B4 LDY dp,x;B5 LDA dp,x;B6 LDX dp,y;B7 LDA [dp],y;B8 CLV imp;B9 LDA abs,y;BA TSX imp;BB TYX imp;BC LDY abs,x;BD LDA abs,x;BE LDX abs,y;BF LDA long,x
C0 CPY immx;C1 CMP (dp,x);C2 REP imm8;C3 CMP sr,s;C4 CPY dp;C5 CMP dp;C6 DEC dp;C7 CMP [dp];C8 INY imp;C9 CMP immm;CA DEX imp;CB WAI imp;CC CPY abs;CD CMP abs;CE DEC abs;CF CMP long
D0 BNE rel;D1 CMP (dp),y;D2 CMP (dp);D3 CMP (sr,s),y;D4 PEI dp;D5 CMP dp,x;D6 DEC dp,x;D7 CMP [dp],y;D8 CLD imp;D9 CMP abs,y;DA PHX imp;DB STP imp;DC JML [abs];DD CMP abs,x;DE DEC abs,x;DF CMP long,x
E0 CPX immx;E1 SBC (dp,x);E2 SEP imm8;E3 SBC sr,s;E4 CPX dp;E5 SBC dp;E6 INC dp;E7 SBC [dp];E8 INX imp;E9 SBC immm;EA NOP imp;EB XBA imp;EC CPX abs;ED SBC abs;EE INC abs;EF SBC long
F0 BEQ rel;F1 SBC (dp),y;F2 SBC (dp);F3 SBC (sr,s),y;F4 PEA abs;F5 SBC dp,x;F6 INC dp,x;F7 SBC [dp],y;F8 SED imp;F9 SBC abs,y;FA PLX imp;FB XCE imp;FC JSR (abs,x);FD SBC abs,x;FE INC abs,x;FF SBC long,x
"""
for line in _tbl.strip().split('\n'):
    for ent in line.split(';'):
        c, mn, mode = ent.split(' ',2); _o(int(c,16), mn, mode)
def a2o(a): return ((a & 0x7f0000) >> 1) | (a & 0x7fff)
def o2a(o): return 0x808000 | ((o & 0x3f8000) << 1) | (o & 0x7fff)
class Dis:
    def __init__(s, rom, cov=None): s.rom=rom; s.cov=cov
    def b(s,a): return s.rom[a2o(a)]
    def one(s, a, m8, x8):
        if s.cov is not None and s.cov[a&0xffffff]&0x80:
            f=s.cov[a&0xffffff]; m8=bool(f&2); x8=bool(f&1)
        op=s.b(a); mn,mode=OPS[op]
        if mode in ('imp','acc'): n=0
        elif mode=='immm': n=1 if m8 else 2
        elif mode=='immx': n=1 if x8 else 2
        elif mode in ('abs','abs,x','abs,y','(abs)','(abs,x)','[abs]','rell','mv'): n=2
        elif mode in ('long','long,x'): n=3
        else: n=1
        ops=[s.b(a+1+i) for i in range(n)]; v=sum(o<<(8*i) for i,o in enumerate(ops))
        bank=a&0xff0000
        if mode=='rel': t=(a+2+(v-256 if v>127 else v))&0xffff|bank; arg='$%06X'%t
        elif mode=='rell': t=(a+3+(v-65536 if v>32767 else v))&0xffff|bank; arg='$%06X'%t
        elif mode in ('immm','immx','imm8'): arg='#$%0*X'%(2*n,v)
        elif mode=='mv': arg='$%02X,$%02X'%(ops[1],ops[0])
        elif mode in ('imp',): arg=''
        elif mode=='acc': arg='A'
        else:
            w={1:2,2:4,3:6}[n]; core='$%0*X'%(w,v); arg=mode.replace('long',core).replace('abs',core).replace('dp',core).replace('sr',core)
        if mn=='REP':
            if v&0x20: m8=False
            if v&0x10: x8=False
        if mn=='SEP':
            if v&0x20: m8=True
            if v&0x10: x8=True
        raw=' '.join('%02X'%s.b(a+i) for i in range(n+1))
        return n+1, '%02X:%04X  %-12s %s %s'%(a>>16,a&0xffff,raw,mn,arg), m8, x8, mn
    def run(s, a, count=40, m8=True, x8=True, stop_at_ret=False):
        out=[]
        for _ in range(count):
            n,txt,m8,x8,mn=s.one(a,m8,x8); out.append(txt); a=(a&0xff0000)|((a+n)&0xffff)
            if stop_at_ret and mn in ('RTS','RTL','RTI','JMP','JML','BRA','BRL'): break
        return '\n'.join(out)
if __name__=='__main__':
    import numpy as np
    rom=open(sys.argv[1],'rb').read(); bank,addr=sys.argv[2].split(':'); a=int(bank,16)<<16|int(addr,16)
    cnt=int(sys.argv[3]) if len(sys.argv)>3 and not sys.argv[3].startswith('-') else 40
    cov=None
    if '--cov' in sys.argv: cov=np.load(sys.argv[sys.argv.index('--cov')+1])
    print(Dis(rom,cov).run(a,cnt,m8='--m16' not in sys.argv, x8='--x16' not in sys.argv))
