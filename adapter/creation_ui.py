"""Character creation geometry and isolated Manual dice palette (Japan Rev 1)."""
from dis65816 import a2o
from name_entry import grid_x

# CPU address, expected source bytes, replacement, purpose. No clean-ROM writes.
EDITS = [
    (0x829f14, 'c0', 'b0', 'v18 record wipe stops at the widened HUD left edge'),
    (0x829f18, 'c0', 'b0', 'v18 record wipe stops at the widened HUD left edge'),
    (0x87A170, '22f8df82', '22009bfe', 'Manual diagram header aligns to interior A-H labels; result header keeps stat-column origin'),
    (0x82959B, '17', '1e', 'Main menu full width'),
    (0x82960F, '04', '02', 'Main choice cursor stays one tile left of aligned title and option text'),
    (0x829612, '04', '02', 'Main choice cursor stays one tile left of aligned title and option text'),
    (0x829615, '04', '02', 'Main choice cursor stays one tile left of aligned title and option text'),
    (0x829618, '04', '02', 'Main choice cursor stays one tile left of aligned title and option text'),
    (0x82973E, '09010c1707000109011317070001', '09010d1507000109011415070001', 'v0.6: 21-column left panels, 56px slots and 9-column HUD; both end at y216'),
    (0x82974D, '0901051707000109011317070001', '0901061507000109011415070001', 'v0.6: 21-column left panels, 56px slots and 9-column HUD; both end at y216'),
    (0x82975C, '0901051707000109010c17070001', '0901061507000109010d15070001', 'v0.6: 21-column left panels, 56px slots and 9-column HUD; both end at y216'),
    (0x82978E, '18', '16', 'v0.6: 21-column left panels, 56px slots and 9-column HUD; both end at y216'),
    (0x8297A4, '05', '06', 'Erase confirmation follows shifted record rows'),
    (0x8297A8, '22cabe88', '220098fe', 'Full-height FE erase confirmation'),
    (0x8298FF, 'c2206400', '5c8085fe', 'Reset HUD allocations even when record one is empty'),
    (0x829964, '22c39080', '220082fe', 'Record-list HUD uses full FE with separate per-slot allocation'),
    (0x829982, '2267e882', '220085fe', 'Record names have independent per-slot glyph allocation'),
    (0x829990, '09180107190001', '091601091a0001', 'v0.6: 21-column left panels, 56px slots and 9-column HUD; both end at y216'),
    (0x82999E, '0a0020071918010309060e0180', '0a0020091a16010309070e0180', 'v0.6: 21-column left panels, 56px slots and 9-column HUD; both end at y216'),
    (0x8299AC, '0a07200719180103090d0e0180', '0a0920091a160103090e0e0180', 'v0.6: 21-column left panels, 56px slots and 9-column HUD; both end at y216'),
    (0x8299BA, '0a0e20071918010309140e0180', '0a1220091a16010309150e0180', 'v0.6: 21-column left panels, 56px slots and 9-column HUD; both end at y216'),
    (0x829A9D, '22f8df82', '222085fe', 'Empty slot label has independent glyph allocation'),
    (0x829AA9, '0906', '0907', 'Empty record labels follow shifted rows'),
    (0x829AAD, '090d', '090e', 'v0.6: 21-column left panels, 56px slots and 9-column HUD; both end at y216'),
    (0x829AB1, '0914', '0915', 'v0.6: 21-column left panels, 56px slots and 9-column HUD; both end at y216'),
    (0x829AE2, '22f8df82', '222085fe', 'Invalid slot label has independent glyph allocation'),
    (0x829B29, '0a180107190020', '0a1601091a0020', 'v0.6: 21-column left panels, 56px slots and 9-column HUD; both end at y216'),
    (0x829B31, '0a180107190720', '0a1601091a0920', 'v0.6: 21-column left panels, 56px slots and 9-column HUD; both end at y216'),
    (0x829B39, '0a180107190e20', '0a1601091a1220', 'v0.6: 21-column left panels, 56px slots and 9-column HUD; both end at y216'),
    (0x829B52, '09180107190001', '091601091a0001', 'v0.6: 21-column left panels, 56px slots and 9-column HUD; both end at y216'),
    (0x829CCE, '5000', '4400', 'First visible sprite pixel aligns with name origin'),
    (0x829CD4, '6000', '5400', 'Second party sprite follows first'),
    (0x829CDA, '7000', '6400', 'Third party sprite follows first'),
    (0x829CE0, '8000', '7400', 'Fourth party sprite follows first'),
    (0x829CE6, '9000', '8400', 'Fifth party sprite follows first'),
    (0x829CEC, 'a000', '9400', 'Sixth party sprite follows first'),
    (0x829D02, '4a', '52', 'v0.6: 21-column left panels, 56px slots and 9-column HUD; both end at y216'),
    (0x829D62, '3068a0', '3c74ac', 'v0.6: 21-column left panels, 56px slots and 9-column HUD; both end at y216'),
    (0x829DAB, 'c220a25e9e', '5c0090feea', 'Queue native HDMA tables for the renderer VBlank'),
    (0x829EEF, 'c0', 'b0', 'v0.6: 21-column left panels, 56px slots and 9-column HUD; both end at y216'),
    (0x82A05D, 'c22022529180', '22009afeeaea', 'Clear stale menu cursors before rebuilding record frames'),
    (0x82A0A8, '06', '07', 'Record cursor follows shifted row'),
    (0x82A0AB, '0d', '0e', 'v0.6: 21-column left panels, 56px slots and 9-column HUD; both end at y216'),
    (0x82A0AE, '14', '15', 'v0.6: 21-column left panels, 56px slots and 9-column HUD; both end at y216'),
    (0x82A0BD, '01011704080105170708010c17070801131707', '01011505080106150708010d15070801141507', 'v0.6: 21-column left panels, 56px slots and 9-column HUD; both end at y216'),
    (0x82A0D3, '1519', '1b1a', 'v0.6: 21-column left panels, 56px slots and 9-column HUD; both end at y216'),
    (0x82A0DC, '15', '13', 'v0.6: 21-column left panels, 56px slots and 9-column HUD; both end at y216'),
    (0x82A0DD, '02', '03', 'Record header vertically centered'),
    (0x82E5F1, 'a5a08d0c42', '220091feea', 'Commit queued record-window tables in VBlank before enabling HDMA'),
    (0x82F925, 'a7a148894000', '5c0095feeaea', 'Measured FE field padding for explicit numeric format $20'),
    (0x87961F, '22d89282', '220081fe', 'Start moves the cursor directly to END, including an empty name'),
    (0x879B4D, 'a90e659f00407e', '220094feeaeaea', 'Left skill adjustment arrow uses a centered native two-tile cursor'),
    (0x879B5F, 'a90e259f00407e', '224094feeaeaea', 'Right skill adjustment arrow uses a centered native two-tile cursor'),
    (0x87A269, '22f8df82', '220087fe', 'Upload full-height FE digits after standalone Manual rolls'),
    (0x87A2C0, '22f8df82', '220087fe', 'Upload full-height FE background result'),
    (0x87A32C, '22f8df82', '220087fe', 'Upload full-height FE money roll'),
    (0x87A4BB, '02000000', '03004000', 'Name grid: full-height FE, separate allocation from header and input'),
    (0x87A4CA, '18', '1e', 'Name frame width matches header'),
    (0x87AA41, '04', '03', 'Gender text origin follows cursor'),
    (0x87AA4F, '0f', '1e', 'Gender frame width'),
    (0x87AA81, '03', '02', 'Male cursor stays one tile left of aligned header and label'),
    (0x87AA84, '09', '08', 'Female cursor and label move together'),
    (0x87AA88, '04', '03', 'Race text origin'),
    (0x87AA96, '1710', '1e15', 'Race frame full width and height'),
    (0x87AB53, '17', '1c', 'Help clear rectangle width'),
    (0x87AB54, '08', '0c', 'Help clear region accommodates four full-height formula rows'),
    (0x87AB5F, '19', '1e', 'Help frame width'),
    (0x87AB60, '0a', '0e', 'Help frame accommodates full-height formula rows'),
    (0x87AD6F, '04', '03', 'Ability mode text origin'),
    (0x87AD7D, '0d', '1e', 'Ability mode frame width'),
    (0x87AEA9, '0200', '0300', 'Manual diagram uses full-height FE'),
    (0x87AEB3, '1c', '1e', 'Manual ability frame width'),
    (0x87AEB4, '14', '15', 'Manual outer frame includes bottom controls'),
    (0x87AEB5, '080207040308020a040608021004030802130406080707040608070d040308071004060807160403', '080207050408020b050408020f05040802130504080707050408070b050408070f05040807130504', 'v0.6: native 5x4 cells retain both FE bitmap rows without replacing either bevel'),
    (0x87AEDE, '0406', '0308', 'Manual first label position'),
    (0x87B31D, '1216', '0e18', 'Create cursor aligned to new controls'),
    (0x87B320, '1716', '1718', 'Help cursor aligned to new controls'),
    (0x87B373, '0100', '0180', 'Manual generated numbers use full FE'),
    (0x87B37A, '04', '32', 'Manual result digits have natural width'),
    (0x87B37E, '0100', '0180', 'Skill costs use full-height FE'),
    (0x87B385, '02', '25', 'Skill XP cost format uses measured FE right alignment; preserve the two-byte source read'),
    (0x87B388, '03070809030c080d0310081203150816', '04080908040c090c0410091004140914', 'v0.6: centered full-height values inside native cells'),
    (0x87B398, '1807180a', '17131715', 'v0.6: Background/Money align to eight evenly spaced description rows'),
    (0x87B39C, 'c6015002060350030604900446059005f001b002', '08021202080312030804120408051205ee046e05', 'v0.6: dice and full FE values share aligned field origins'),
    (0x87B3B6, '0200', '0300', 'Result numbers use full-height FE'),
    (0x87B3C0, '1c', '1e', 'Ability results frame width'),
    (0x87B3C9, '06701e000104', '030a07030a07', 'Position-only prelude; audited direct entry owns all result fields'),
    (0x87B4B0, '0d0f', '100f', 'Background heading aligned with right pane'),
    (0x87B587, '0e', '10', 'Skill result heading aligned after wider stat names'),
    (0x87B58B, '02000000', '0300a000', 'Skill results start at $2340 after expanded stat and Background text'),
    (0x87B631, '0d16', '1016', 'Yes cursor under prompt'),
    (0x87B634, '1316', '1716', 'No cursor under prompt'),
    (0x87B638, '04', '03', 'Skill choices text origin'),
    (0x87B646, '14', '1e', 'Skill selection frame width'),
    (0x87BF96, '0200', '0300', 'Registration numbers use full FE'),
    (0x87BFA0, '1c', '1e', 'Registration frame width'),
    (0x87C0A3, '00000000', '0100a000', 'Registration skills start at $2340 after full stat-name text'),
    (0x87C0B3, '10', '11', 'Registration skills align with XP'),
    (0x8A990B, 'da5aa20000', '5c0080feea', 'Intro converts FE white/shadow into transparent scrolling pixels'),
    (0x829793, '07', '07', 'v0.6: 21-column left panels, 56px slots and 9-column HUD; both end at y216'),
    (0x829CF2, '3800', '3800', 'v0.6: 21-column left panels, 56px slots and 9-column HUD; both end at y216'),
    (0x87A33A, '22c49282', '22409cfe', 'v0.6: blink Create cursor while awaiting result confirmation'),
    (0x87BA22, '14029402140394031404940414059405', '12029202120392031204920412059205', 'v0.6: decrement arrows cannot overwrite FE levels at column10'),
    (0x879B74, '2250d380', '22009ffe', 'v0.6: upload vertically aligned skill arrows before native cursor flush'),
]

for i in range(7):
    EDITS.append((0x87AB3B+i*3, '03', '02', 'Race choice cursor'))
for i in range(3):
    EDITS.append((0x87ADB7+i*3, '03', '02', 'Ability mode cursor'))
for i in range(9):
    EDITS.append((0x87B6FD+i*3, '03', '02', 'Skill choice cursor'))

def owned_ranges():
    return [(a2o(a), a2o(a)+len(bytes.fromhex(old))) for a,old,_,_ in EDITS] + [
        (a2o(a),a2o(a)+4) for a in (0x87A235,0x87A298,0x87A2E0)] + [(a2o(0x829E5E),a2o(0x829E5E)+15),(a2o(0x829EDE),a2o(0x829EDE)+15)] + [(a2o(0x87A8B3),a2o(0x87A8B3)+396)]

def patch_rom(rom,clean):
    changes=[]
    for address,old,new,reason in EDITS:
        p=a2o(address);before=bytes.fromhex(old);after=bytes.fromhex(new)
        assert clean[p:p+len(before)]==before, (hex(address),reason)
        assert len(before)==len(after)
        rom[p:p+len(after)]=after
        changes.append(dict(address=f'{address:06X}',old=old,new=new,reason=reason))

    native=bytearray(clean[a2o(0x829DAB):a2o(0x829E5E)])
    assert native[-1]==0x60
    native[-1]=0x6B
    rom[a2o(0xFE9200):a2o(0xFE9200)+len(native)]=native
    # Native tables: 48px header region, three 56px rows, then 8px bottom margin.
    rom[a2o(0x829E5E)]=48
    
    for a in [0x829E61,0x829E64,0x829E67]:rom[a2o(a)]=0xB8
    rom[a2o(0x829E6A)]=8
    rom[a2o(0x829EDE)]=48
    
    for a in [0x829EE1,0x829EE4,0x829EE7]:rom[a2o(a)]=56
    rom[a2o(0x829EEA)]=8

    nav=a2o(0x87A8B3)
    for i in range(132):
        if clean[nav+i*3]==15:
            rom[nav+i*3+1]=grid_x(clean[nav+i*3+1])

    # Relocate only the creation callers' original dice routine. Preserve all
    # timing, RNG, input and result operations byte-for-byte. Palette 5 is unused
    # by these creation screens; palette 7 belongs to FE text, palette 6 to the
    # original dice input prompt. The general game dice routine is untouched.
    start,end,target=0x8699E2,0x869A90,0xC0DC00
    code=bytearray(clean[a2o(start):a2o(end)])
    for old,new,count in [
        ('8f21717e','2200a3fe',1),('8f23717e','8f13717e',1),('8f25717e','8f15717e',1),
        ('a92a3c','a9f635',2),('69233c','69ef35',2),
        ('22569986','220086fe',1),
        ('4c279a','4c45dc',1),
        ('9f40407e','22409dfe',2),('9f42407e','22809dfe',2),
        ('a97b73','a9ff7f',1),('a95820','a90000',1),
    ]:
        before,after=bytes.fromhex(old),bytes.fromhex(new)
        assert code.count(before)==count,old
        code=code.replace(before,after)
    assert len(code)==end-start and target+(0x869A27-start)==0xC0DC45
    rom[a2o(target):a2o(target)+len(code)]=code
    for address in (0x87A235,0x87A298,0x87A2E0):
        p=a2o(address)
        assert clean[p:p+4]==bytes.fromhex('22e29986')
        rom[p:p+4]=bytes.fromhex('2200dcc0')
    # Original dice artwork receives a three-pixel margin to match FE ink.
    dice=clean[a2o(0x968B40):a2o(0x968B40)+112]
    blank=bytes([255,0])*8
    for target,pad in [(0xFEA100,3)]:
        glyphs=[bytes([255,0])*pad+dice[i*16:(i+1)*16]+bytes([255,0])*(8-pad) for i in range(7)]
        blob=b''.join(g[:16] for g in glyphs)+b''.join(g[16:] for g in glyphs)
        rom[a2o(target):a2o(target)+len(blob)]=blob
    # Native adjustment arrows shifted up one pixel for the FE ink center.
    arrows=clean[721088:721088+32]
    assert arrows.hex()=='ff00ff00ff00ff005fa04fb047b843bc41be43be47bc4fb85fb0ffa0ff00ff00'
    aligned=arrows[2:]+bytes([255,0])
    rom[a2o(0xFEA200):a2o(0xFEA200)+32]=aligned
    return changes
