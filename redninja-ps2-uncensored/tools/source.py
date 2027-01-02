"""Assembles the menu / stick code embedded in RedNinja_Patch.ps1 and the stub used by the pnach files (pip install keystone-engine).

Run it to check that the source below still matches the embedded bytes.
RECT cursor, MUL speed table, LAB/OFF/ON/LVL draw lists (u0, v0, u1, x, y),
INPUT left/right handling, DR draw loop, DRAW extra rows, STICK speed, YAW inversion.
Settings live in save data: *(0x70003FF8) + 0xD35 (inversion), + 0xD36 (speed, -2..2).
"""
import struct
from keystone import *
k=Ks(KS_ARCH_MIPS,KS_MODE_MIPS32|KS_MODE_LITTLE_ENDIAN)
BASE=0x366da0;LIM=0x367440
DATA=0x366db0
fl=lambda *a:struct.pack('<%df'%len(a),*a)
data=b'';sym={}
def add(n,b):
    global data
    while len(data)%16:data+=b'\0'
    sym[n]=DATA+len(data);data+=b
add('RECT',fl(15,165,0,0, 35,215,0,0, 35,265,0,0, 50,315,0,0))
add('MUL',fl(.4,.7,1.0,1.4,1.8))
Y2,Y3=270,320
add('LAB',fl(320,64,364,84,Y2, 168,128,226,128,Y2, 320,96,416,84,Y3, 90,192,118,180,Y3))
add('OFF',fl(60,128,120,300,Y2)); add('ON',fl(60,96,120,300,Y2))
C={c:320+24*i for i,c in enumerate('最较低高标准')}
add('LVL',b''.join(fl(C[a],128,C[a]+24,306,Y3, C[b],128,C[b]+24,330,Y3) for a,b in('最低','较低','标准','较高','最高')))
while len(data)%16:data+=b'\0'
CODE=DATA+len(data)
def la(r,s,o=0):
    v=sym[s]+o;h=(v+0x8000)>>16;l=v&0xffff;l-=(l&0x8000)*2
    return f'lui {r},{h}; addiu {r},{r},{l}'
def hl(s,o=0):
    v=sym[s]+o;h=(v+0x8000)>>16;l=v&0xffff;return h,l-(l&0x8000)*2
parts={}
parts['INPUT']=f'''
addiu $at,$zero,1; bne $v1,$at,1f; nop; j 0x3c097c; nop
1: srl $v0,$s0,4; or $v0,$v0,$s0; andi $v0,$v0,12; beqz $v0,9f; lui $a0,0x7000; lw $a0,0x3ff8($a0)
addiu $at,$zero,2; bne $v1,$at,2f; nop
lbu $v1,0xd35($a0); xori $v1,$v1,1; b 8f; sb $v1,0xd35($a0)
2: lb $v1,0xd36($a0); andi $v0,$v0,4; beqz $v0,3f; nop
slti $at,$v1,-1; bnez $at,9f; addiu $v1,$v1,-1; b 8f; sb $v1,0xd36($a0)
3: slti $at,$v1,2; beqz $at,9f; addiu $v1,$v1,1; sb $v1,0xd36($a0)
8: move $a0,$zero; jal 0x11a3e0; addiu $a1,$zero,1
9: j 0x3c09e0; nop'''
parts['DR']='''
move $s4,$ra
1: lwc1 $f0,0($s0); lwc1 $f1,4($s0); lwc1 $f2,8($s0); lwc1 $f3,12($s0); lwc1 $f4,16($s0)
lui $at,0x4200; mtc1 $at,$f5
swc1 $f0,0x80($sp); swc1 $f1,0x84($sp); swc1 $f2,0x88($sp); add.s $f6,$f1,$f5; swc1 $f6,0x8c($sp)
swc1 $f3,0x90($sp); swc1 $f4,0x94($sp); sub.s $f6,$f2,$f0; add.s $f6,$f6,$f3; swc1 $f6,0x98($sp); add.s $f6,$f4,$f5; swc1 $f6,0x9c($sp)
lui $at,0x3f80; sw $at,0xa0($sp); sw $at,0xa4($sp); sw $at,0xa8($sp); sw $at,0xb0($sp); sw $zero,0xb4($sp); addiu $at,$zero,1; sw $at,0xb8($sp)
lui $at,0x50; lw $at,0x11d4($at); sw $at,0xac($sp)
lw $a0,0x18($s3); addiu $a1,$sp,0x80; addiu $a2,$sp,0x90; addiu $a3,$sp,0xa0; jal 0x3cc608; move $t0,$zero
addiu $s1,$s1,-1; bgtz $s1,1b; addiu $s0,$s0,20
jr $s4; nop'''
def asm(t,a):
    import re
    t=re.sub(r'\b(\d)[fb]\b',r'L\1',t);t=re.sub(r'(?m)^(\d):',r'L\1:',t)
    b,_=k.asm('.set noreorder; .set noat;\n'+t,a);return bytes(b)
out=b''
for n in('INPUT','DR'):
    sym[n]=CODE+len(out);out+=asm(parts[n],sym[n])
sym['DRAW']=CODE+len(out)
out+=asm(f'''
{la('$s0','LAB')}; jal {sym['DR']}; addiu $s1,$zero,4
lui $v0,0x7000; lw $v0,0x3ff8($v0); lbu $v1,0xd35($v0)
{la('$s0','OFF')}; beqz $v1,1f; nop; {la('$s0','ON')}
1: jal {sym['DR']}; addiu $s1,$zero,1
lui $v0,0x7000; lw $v0,0x3ff8($v0); lb $v1,0xd36($v0); addiu $v1,$v1,2; sll $v0,$v1,5; sll $v1,$v1,3; addu $v1,$v1,$v0
{la('$s0','LVL')}; addu $s0,$s0,$v1; jal {sym['DR']}; addiu $s1,$zero,2
mtc1 $zero,$f12; addiu $a0,$zero,1; j 0x3c1120; nop''',sym['DRAW'])
h,l=hl('MUL',8);sym['STICK']=CODE+len(out)
out+=asm(f'''lui $v1,0x7000; lw $v1,0x3ff8($v1); lb $v1,0xd36($v1); sll $v1,$v1,2; lui $at,{h}; addu $at,$at,$v1; lwc1 $f0,{l}($at)
mul.s $f21,$f21,$f0; mul.s $f22,$f22,$f0; lw $v1,0x50($sp); j 0x16e730; nop''',sym['STICK'])
sym['YAW']=CODE+len(out)
out+=asm('''lui $at,0x7000; lw $at,0x3ff8($at); lbu $at,0xd35($at); beqz $at,1f; lui $at,0xb851; lui $at,0x3851
1: ori $at,$at,0xb717; mtc1 $at,$f12; j 0x16f2ac; nop''',sym['YAW'])
blob=asm('jr $ra; nop; nop; nop',BASE)+data+out
assert DATA==BASE+16 and BASE+len(blob)<=LIM,(hex(len(blob)))

# pnach only. 0x23FF94 (end of the dismemberment animation lookup) jumps here:
# replace 127, whose motion the Japanese version altered, by 117 or 118 (types 4 and 5: 117 only)
STUB = 0x367180
stub = asm('''addiu $at,$zero,127; bne $v0,$at,9f; nop
addiu $sp,$sp,-16; sw $ra,0($sp); sw $a3,4($sp)
jal 0x3f0fb8; nop
lw $a3,4($sp); lw $ra,0($sp); andi $v0,$v0,1
lbu $v1,0x12a($a3); addiu $v1,$v1,-4; sltiu $v1,$v1,2; beqz $v1,1f; nop; move $v0,$zero
1: addiu $v0,$v0,117; addiu $sp,$sp,16
9: jr $ra; nop''', STUB)


if __name__ == '__main__':
    import base64, pathlib
    top = pathlib.Path(__file__).parent.parent
    flat = ''.join((top / 'RedNinja_Patch.ps1').read_text('utf-8-sig').split())
    print('menu', 'match' if base64.b64encode(blob).decode() in flat else 'DIFFERENT')
    words = struct.unpack('<%dI' % (len(stub) // 4), stub)
    for f in sorted((top / 'pnach').glob('SLPM*')):
        ok = all('%08X,extended,%08X' % (0x20000000 | STUB + 4 * i, w) in f.read_text() for i, w in enumerate(words))
        print('stub', f.name, 'match' if ok else 'DIFFERENT')
