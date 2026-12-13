from settings import *
from guide_content import CHAPTERS,DECISIONS
import base64,copy,json,re
from html import escape as h
from bs4 import BeautifulSoup as Soup
def readj(path):return json.loads(path.read_text('utf8'))
def savej(path,obj):path.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n','utf8')
template=(T/'1_guide/2-complete-walkthrough.html').read_text('utf8')
src=Soup(template,'html.parser')
style=re.search(r'<style\b[^>]*>.*?</style>',template,re.S)[0].replace('oni-guide','sw2-guide')
svg=re.search(r'<svg\b.*?</svg>',template,re.S)[0]
script=str(src.select_one('script[data-js]'))
original=src.script['data-js'];js=base64.b64decode(original).decode().replace('oni-guide','sw2-guide').replace('oniGuide.v1','sw2Guide.v1')
script=script.replace(original,base64.b64encode(js.encode()).decode())
bar=str(src.select_one('.og-bar'))+str(src.select_one('#og-nores'))
links={k:(url(k),title) for k,f,slug,title,description in PAGES}
def link(k,text=None):return f'<a href="{url(k)}">{h(text or links[k][1])}</a>'
def sec(id,title,body):return f'<section class="og-sec" id="{id}"><h2>{h(title)}</h2>{body}</section>'
def nav(key):
    labels={'hub':('📖','Start in Oran'),'walkthrough':('🗺️','Follow a scenario'),'missables':('⏳','Check the next fork'),'battle':('⚔️','Look up a command'),'market':('💰','Compare prices')}
    return '<nav class="og-related" aria-label="Related guides"><div class="og-callouts">'+''.join(f'<a class="og-callout og-rel" href="{u}"><span class="og-emoji">{labels[k][0]}</span><b>{h(t)}</b><span>{labels[k][1]}</span></a>' for k,(u,t) in links.items() if k!=key)+'</div></nav>'
def step(id,body,chip='Route',miss=False):
    return f'<li class="og-f og-t-main" data-miss="{int(miss)}" data-id="{id}"><input class="og-ck" type="checkbox" data-id="{id}" aria-label="Mark {id} done"><div class="og-stxt"><span class="og-chip main">{chip}</span>{h(body)}</div></li>'
def decision(n,back=False):
    title,body,refs=DECISIONS[n];id=f'decision-{n:02}'
    back_link=f'<p><a href="{url("walkthrough")}#chapter-{n:02}">Scenario {n} walkthrough →</a></p>' if back else ''
    return f'<div class="og-item og-f og-missable" id="{id}" data-miss="1" data-id="{id}"><div class="og-ihead"><input class="og-ck" type="checkbox" data-id="{id}" aria-label="Mark decision reviewed"><div><span class="og-kind">Decision</span><div class="og-ititle">{h(title)}</div></div></div><p>{h(body)}</p>{back_link}</div>'
def details(title,body):return f'<details class="og-det"><summary>{h(title)}</summary>{body}</details>'
def stat(entries):return '<div class="og-stat">'+''.join(f'<div><b>{n}</b><span>{h(t)}</span></div>' for n,t in entries)+'</div>'
def credit():
    return sec('sources','Sources and credits',"""<p>English labels and event evidence come from the Japanese Rev 1 and English v0.23 ROM readback. The scenario numbering and travel directions follow <a href="https://odoru7094.zashiki.com/SWko2.html">Take It! — Sword World Scenario Guide 2</a> (Japanese, undated). Individual event records are listed under each scenario. A line in the script establishes what can be said or offered. Directions and trigger sequences follow the public route unless identified as tested.</p><p>For the historical setting and the two endings, see <a href="https://www.d4e.co.jp/info/media/20230228_d4e_newsrelease.pdf">D4 Enterprise’s 2023 reissue announcement</a>. The branch comparison also uses <a href="https://w.atwiki.jp/storytellermirror/pages/1013.html">the Japanese player account archived in 2020</a> and <a href="https://superfamicomrpgs.blogspot.com/2020/12/game-53-sword-world-sfc-2.html">Kurisu’s 2020 playthrough</a>. Combat displays, party menus and selected prices were checked in Mesen 2.2.1. The complete route and exact ending flags still await a full playtest of this patch.</p><p>Original game by T&amp;E Soft with Group SNE. Thanks to the players who documented the Japanese release and the Lil’ Manster team for the patch font. Found an error? Leave the scenario, patch version and a screenshot in the comments.</p>""")
def walkthrough():
    sections=[sec('prepare','Before leaving Oran',"<p>Create a character and spend starting XP on the skills you want to use. Recruit companions at the inns. A healer helps after a fight, a shaman can use Sense Aura, and a priest or bard offers a way to help the dead in the mist. Keep a separate in-game save before the Zain border and again before the Romarl tournament.</p><p>The two border scenarios are alternatives. The early visit to Dudent also depends on what you do in Romarl. Jump to the scene you are playing. Later sections reveal its solution.</p>")]
    toc='<nav class="og-toc" id="contents"><h2>Scenarios</h2><ol>'+''.join(f'<li><a href="#chapter-{n:02}">{h(c[0])}</a><span class="og-mini" data-chp="chapter-{n:02}"></span></li>' for n,c in enumerate(CHAPTERS,1))+'</ol></nav>'
    sections.append(sec('companions','Who to bring',"""<div class="og-grid2"><div class="og-card og-f"><h3>Salem</h3><p>At the inn, look for the scholar from the Academy of Sages. Salem introduces himself as both a sorcerer and a priest of Rada. His priest skills give a party a way to help with the spirits in scenario 5.</p></div><div class="og-card og-f"><h3>Matiara</h3><p>The half-elf thief offers spirit magic as well as thieving skills. Sense Aura is particularly useful when the party has to tell a disguised creature from a human in Elemia.</p></div><div class="og-card og-f"><h3>Arvel and Parmia</h3><p>Find Arvel while exploring the ruins near Oran. Parmia introduces herself on the journey back to her village. If the party is full at the Silver Fox Inn, decide who can make room for her before you spend the night.</p></div></div><p>Script evidence: M079_000, M07A_000, M07C_004, M069_003 and M07E_004.</p>"""))
    for n,(title,area,steps,refs) in enumerate(CHAPTERS,1):
        ident=f'chapter-{n:02}'
        body=''.join(step(f's{n:02}-{j}',s) for j,s in enumerate(steps,1))
        aside=decision(n) if n in DECISIONS else ''
        source=details('Script evidence','<p>'+h(refs.replace(' ', ', '))+'. Route order and directions follow Take It!, scenario '+str(n)+'.</p>')
        sections.append(f'<section class="og-ch" id="{ident}"><div class="og-ch-head"><span class="og-chnum">{n:02}</span><div><span class="og-chkick">SCENARIO {n:02}</span><h2>{h(title)}</h2></div><span class="og-chprog" data-chp="{ident}"></span></div><p class="og-areas">{h(area)}</p><ol class="og-steps">{body}</ol>{aside}{source}</section>')
    return toc+''.join(sections)+credit()
def choices():
    body='<p>Keep separate saves at the route forks if you want to play both paths. Ticking a decision here also marks it in the walkthrough.</p>'
    for n in DECISIONS:
        card=decision(n,True)
        if n==27:
            card+=details("Spoilers — Arvel's future","<p>The Dudent account ends with Arvel still traveling as an adventurer. On the other route he takes Palmar's journal back to Oran and regains his place in the Order of the Wheel. The epilogue text is recorded in M026_002 and M027_002.</p>")
        body+=sec(f'fork-{n:02}',f'{n:02} · '+CHAPTERS[n-1][0],card)
    return body
def battle():
    instructions=[
        ('Read the portrait','On the field the arrow identifies the active fighter. Match the portrait to the character whose command you are choosing.'),
        ('Move and attack','Use the D-pad to choose a square inside the highlighted movement area. Press A, select Attack, move the cursor onto an opponent and confirm. Check the target named in the log.'),
        ('Read the result','The attack message names the attacker and then the target. The following message reports damage or a dodge. After a hit, check HP on the right. A fallen ally remains listed there.'),
        ('Use Wait','Wait offers Focus on Evasion and Focus on Resistance. Use the former when bracing for a physical attack and the latter to resist effects.'),
        ('Choose a display','Outside battle, open Options and select Battle Mode. Dice Battle shows the rolls, Text Battle prints the outcome and Action Battle uses field animations. Open Battle Icon Guide to look up a symbol.'),
        ('Check magic and equipment',"Open Magic to see the available spells and their costs. The receptionist at the Mages' Guild explains that sorcery requires a Mage Staff. Equip common runes to give another character access to certain sorcery spells."),
        ('Check the full line','With five or six party members, the English attack message wraps before the target. At three-digit HP or MP the panel uses compact H and M labels.'),
    ]
    body=sec('turn','One turn on the field','<ol class="og-steps">'+''.join(step('battle-'+str(i),name+'. '+t,'Tip') for i,(name,t) in enumerate(instructions,1))+'</ol>')
    effects=readj(D/'effects.json')
    for family in dict.fromkeys(e['family'] for e in effects):
        seen=set();rows=[]
        for e in effects:
            key=e['name'],e['effect']
            if e['family']!=family or key in seen:continue
            seen.add(key)
            rows.append(f'<tr class="og-f"><td>{h(e["name"])}</td><td>{h(e["effect"])}</td></tr>')
        body+=sec('effects-'+family.lower().replace(' ','-'),family,details('Look up names and effects', '<table><thead><tr><th>Name</th><th>In-game effect</th></tr></thead><tbody>'+''.join(rows)+'</tbody></table>'))
    return body+sec('evidence','How these effects were checked','<p>Names and descriptions were paired by their pointer-table slot in Japanese Rev 1 and read in English from v0.23. Repeated identical pairs appear once per family. Combat inputs were observed in Mesen. Costs, resistances and success rates depend on context.</p>')
def market():
    prices=readj(D/'market.json')
    titles=['Arms stall','A separate offer','Flowers','Jewelry','Animals','Art','Magic goods','Food',"Nateira's Shop"]
    b=sec('errand',"Muzzle's errand",'<p>Start in Romarl at the Red Armor Inn. Hear what Muzzle wants before you buy anything. At the market, an inexpensive gift can be a better match than the expensive item beside it. '+link('walkthrough','See the route')+' in scenario 15.</p>')
    for j,(table,title) in enumerate(zip(prices,titles,strict=True)):
        rows=''.join(f'<tr class="og-f"><td>{h(a["label"])}</td><td>{a["gamel"]:,}</td></tr>' for a in table['rows'])
        b+=sec('stall-'+str(j+1),title,'<table><thead><tr><th>Offer</th><th>Gamel</th></tr></thead><tbody>'+rows+'</tbody></table><p>'+h(table['id']+' · '+table['evidence'])+'</p>')
    b+=sec('shopping','Gift checklist','<ol class="og-steps">'+''.join(step('gift-'+str(i),s,'Gift') for i,s in enumerate(['Long Spear from the arms stall.','Smoked Fish from the food stand.','Pearl Necklace from the jeweler.','Everlasting Bouquet from the magic goods list.','Wedding Ring from the alley encounter.']))+"""</ol><p>The 1,000-Gamel voucher is a separate event reward. The price selector also lists a Unicorn Horn at 200,000 Gamel. The quest purchase is the Satyr's Horn at 1,000.</p>""")
    return b
def hub():
    cards=''.join(f'<div class="og-card"><h3>{link(k)}</h3><p>{h(des)}</p></div>' for k,_,_,_,des in PAGES[1:])
    return """<p class="og-lead">The broken bridge on the Siril River can be crossed two ways. A prisoner in Romarl can leave the arena with his freedom or watch you collect the purse. Start at the inn in Oran and follow the jobs you choose along the Freeman’s Road.</p>"""+stat([(27,'scenarios'),(2,'endings'),(3,'battle displays'),(9,'market lists')])+sec('guides','Guides','<div class="og-grid2">'+cards+'</div>')+sec('patch','Play in English','<p>'+link('patch','Download the v0.23 English patch')+' for the Japanese Rev 1. Clean CRC32 CB148365. Patched CRC32 473A7DA3.</p>')
builders={'hub':hub,'walkthrough':walkthrough,'missables':choices,'battle':battle,'market':market}
def doc(title,body):
    body=body.replace("@import url('https://fonts.googleapis.com/css2?family=Press+Start+2P');", "@font-face{font-family:'Press Start 2P';src:url('PressStart2P.ttf') format('truetype');font-display:swap}")
    return '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+h(title)+'</title><style>body{margin:0 auto;max-width:1100px;padding:0 12px;font:16px/1.5 system-ui;color:#16233a}*,*::before,*::after{box-sizing:border-box}img{max-width:100%;height:auto}</style></head><body>'+body+'</body></html>'
def localize(html):
    for k,f,*_ in PAGES:html=html.replace('href="'+url(k)+'"','href="'+f+'"').replace('href="'+url(k)+'#','href="'+f+'#')
    return html.replace('href="'+PATCH+'"','href="patch.html"').replace(UPLOAD+'sw2-english-patch-','../../2_patch_post/media/sw2-english-patch-').replace(UPLOAD+'og-sw2-','../og/og-sw2-')
for k,f,slug,title,description in PAGES:
    hero=f'<header class="og-hero">{svg}<div><p class="og-kicker">GAME TRANSLATE · SNES GUIDE</p><p class="og-title">Sword World SFC 2<br>{h(title)}</p><p class="og-sub">{h(description)}</p></div></header>'
    html=f'<div id="sw2-guide" class="og">{style}{hero}'+(nav(k)+bar if k!='hub' else '')+builders[k]()+ (script if k!='hub' else '')+'</div>'
    (G/f).write_text(html,'utf8')
    (G/'preview'/f).write_text(doc(title,localize(html)),'utf8')
preview=localize((P/'post.html').read_text('utf8'))
preview=re.sub(r'\[if_donator\].*?\[/if_donator\]','',preview,flags=re.S)
for a,b in {'[if_free]':'','[/if_free]':'','[patch_url]':'../../2_patch_post/media/'+PATCHZIP,'[patch_attrs]=""':'','[patch_label]':'Download patch','[patch_sub]':'BPS and readme','href="/support/"':'href="https://gametranslate.us/support/"','href="/how-to-download/"':'href="https://gametranslate.us/how-to-download/"'}.items():preview=preview.replace(a,b)
(G/'preview/patch.html').write_text(doc('English patch v0.23',preview),'utf8')
live=Soup(Path(sys.argv[3]).read_text('utf8'),'html.parser')
root=live.select_one('#gt-guides-hub');grid=root.select_one('.gth-grid');card=copy.deepcopy(grid.select_one('.gth-card'))
card['data-title']=GAME;card['data-genre']='RPG';card['data-year']='1994';card['data-maps']='0';card['data-order']=str(max(int(c['data-order']) for c in grid.select('.gth-card'))+1)
card['data-img']=UPLOAD+'sw2-english-patch-title.png';card.h3['id']=SLUG;card.h3.a['href']=BASE;card.h3.a.string=GAME
card.select('.gth-meta span')[-1].string='1994 · RPG'
card.select_one('.gth-blurb').string="Follow Arvel west from Oran. Find the two routes into Zain, the arena decision and the elemental puzzles at the end of the road."
for el,(n,t) in zip(card.select('.gth-stat'),[(27,'scenarios'),(2,'endings'),(9,'price lists')],strict=True):
    el.b.string=str(n);el.small.string=t
for el,(k,_,_,title,_) in zip(card.select('.gth-btns a'),PAGES[1:],strict=True):el['href']=url(k);el.span.string=title
card.select_one('.gth-patch')['href']=PATCH
def svgcase(s):return s.replace('viewbox=','viewBox=').replace('preserveaspectratio=','preserveAspectRatio=')
(G/'hub-card.html').write_text(svgcase(str(card)),'utf8')
# Deliver an offline card preview; exercise insertion into the complete current page in QA.
grid.insert(0,card)
work=R/'analysis/sw2guide';(work/'live-card-preview.html').write_text(doc('Guides',svgcase(str(root))),'utf8')
for old in grid.select('.gth-card')[1:]:old.decompose()
for a in root.select('a[href^="/"]'):
    if a['href'] not in {url(k) for k in links}|{PATCH}:a['href']='https://gametranslate.us'+a['href']
(G/'preview/0-guides.html').write_text(doc('Guides',localize(svgcase(str(root)))),'utf8')
m=readj(T/'bundle.json');m['game']=GAME;m['media']=[v for v in m['media'] if v['path']!='1_guide/maps'];m['patch'].update(file='2_patch_post/media/'+PATCHZIP,folder=SLUG)
post=m['post'];post.update(title='Sword World SFC 2 English Patch (SNES) – v0.23',slug=SLUG+'-english-patch',version='0.23',tags=[GAME,'T&E Soft','Super Famicom','SNES RPG','English patch','fan translation'],excerpt='Travel from Oran to Palmar with Arvel in this English translation for Japanese Rev 1. Version 0.23 improves battle log wrapping, compact HP/MP and market prices.')
post['featured']=dict(file='sw2-english-patch-featured.png',alt='Sword World SFC 2 English patch with the title screen, Plum at the harbor and the Battle Mode menu')
post['seo'].update(title=post['title'],description=post['excerpt'],keywords=[GAME+' English patch',GAME+' translation',JP],og_image=post['featured']['file'])
for p,(key,f,slug,title,desc) in zip(m['pages'],PAGES,strict=True):
    p.update(key=key,html='1_guide/'+f,slug=slug,title=GAME if key=='hub' else GAME+' '+title)
    p['seo'].update(title=GAME+' '+title+' (SNES)',description=desc,keywords=[GAME+' '+title],og_image='og-sw2-'+key+'.png')
savej(OUT/'bundle.json',m)
