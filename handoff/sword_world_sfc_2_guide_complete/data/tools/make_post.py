from settings import *
from html.parser import HTMLParser
from html import escape
from zipfile import ZipFile, ZIP_DEFLATED
from bs4 import BeautifulSoup
import hashlib,re
# Text slots in the accepted release post. CSS, shortcodes and all tag boundaries stay verbatim.
slots={
0:'GAME TRANSLATE · SNES · ENGLISH PATCH v0.23',1:GAME,3:"Build your adventurer in Oran, meet Arvel and travel the Freeman's Road. This English patch translates the catalogued event text and game menus. Version 0.23 fixes crowded battle logs, three-digit MP and price alignment.",
7:'⬇ [patch_label] v0.23',17:'Build dated November 21, 2026 · Clean Japanese Rev 1 required (CRC32 CB148365)',19:JP,23:'1994 · Japan',25:'T&E Soft',27:'T&E Soft',31:GAME,33:'Legend of the Ancient Giant',34:') takes the rules of the Japanese tabletop RPG to the Super Famicom. In Oran, a young adventurer takes a job exploring ruins and meets Arvel, a knight investigating a murder.',
35:'The road west runs through flooded villages, rival guilds and an arena where a prisoner can win his freedom. Your decision about',36:'Earthcleaver',37:"can change the journey that follows.",
39:'Original title screen on v0.23',40:'Plum examines the harbor wall',41:'Choosing Text Battle in Options',42:'The party at the harbor',43:'Allocating skills during character creation',44:"Shopping at the Mages' Guild",
46:'Catalogued story',49:'The tracked event records have English text, including choices and conditional speech. The percentage covers entries in the translation catalog.',
50:'Catalogued menus',53:'Character creation, field commands, shops and battle options are represented in the catalog.',54:'Catalogued battle text',56:'Command and result strings have been read back from the built ROM. The long attack line was also tested with parties of four, five and six.',
57:'Catalogued items, skills',60:'Tracked item, skill and character labels use the same spellings as the guide.',61:'Build',62:'readback',64:'All 5,881 catalog records were accounted for on readback. The title artwork retains its original logo. Additional uncatalogued text and a full playthrough remain open QA questions.',
65:'Inside the English patch',68:'Four speech styles',69:'Event dialogue follows the speech style chosen at character creation. Enter a name of up to',70:'five letters',71:'for your adventurer.',
74:'Room for long attack messages',75:'Choose',76:'Attack',77:'with',78:'A',79:'and select a target. With five or six party members, the target moves to the second line. Use',80:'Text Battle',81:'or',82:'Dice Battle',83:'to follow the results.',
86:'Readable battle modes',87:'Open the field menu, select',88:'Options',89:'and open',90:'Battle Mode',91:'. Choose',92:'Dice Battle',93:'to see the rolls or',94:'Text Battle',95:'to read the result.',
98:'Field commands',99:'Press',100:'X',101:'on the field to open the menu. An empty inventory now gives an',102:'Items',103:'message. The menu also offers',104:'Magic',105:',',106:'Equipment',107:',',108:'Status',109:'and',110:'System',111:'.',
113:'PARTY',114:'Three-digit HP and MP',115:'The party panel switches to a compact label when HP or MP reaches',116:'100',117:'. The final MP digit was checked at 100, 144 and 255.',
120:'Aligned prices',121:'The black market aligns Gamel in its multi-row price lists. The painting, statue and jewel box keep their original prices and order.',
122:'Controls used in the guide',126:'Battlefield',127:'D-pad',128:'then',129:'A',130:'Pick a square, then open the command menu',131:'Field',132:'X',133:'Open the field menu',134:'Command selection',135:'↑',136:'↓',137:'←',138:'→',139:'Move the cursor',140:'Menus',141:'A',142:'B',143:'Confirm or go back',
147:'Sword World SFC 2 (Japan) (Rev 1)',148:'without a copier header. The clean dump is 2,097,152 bytes.',149:'CRC32 CB148365',150:'SHA-1 a90412a32828fdf02968bf7b1f2efd57453ef031',151:'A 2,097,664-byte dump may have a 512-byte header. Verify the unheadered checksum before applying the patch.',
154:BPS,156:'Apply the BPS.',159:'in your browser. Select the clean dump and the .bps file, then choose',164:'4 MiB',165:'with the following checksums.',166:'CRC32 473A7DA3',167:'SHA-1 2f5344ca08fad9d8acbd49f45eb0a8b01b610e28',
170:'Mesen 2.2.1',171:'. For the documented build, open',172:'SwordWorld2-English.sfc',173:'in the emulator and start a new game or load your in-game save.',
175:'Apply v0.23 to a fresh copy of the clean Japanese Rev 1. Back up your in-game save and keep the ROM basename used by your emulator. Load save states only with their matching ROM build.',
177:'Source discovery and 57 editorial proposals remain open. The Japanese title artwork is retained.',178:'The QA route covered character creation, selected menus, battle layouts and price lists. Both endings, every shop on foot, other emulators and hardware await full playtesting.',
183:' — 27 scenarios, including the two approaches to Zain',185:' — decisions at the river, border and arena',186:'Battle guide',187:' — commands, positioning and battle displays',188:'Black market',189:'prices',
191:'What does the readback cover?',192:'It checks 5,881 tracked records. All matched. The completed checks do not establish that every possible text source has been discovered.',193:'Why did my attack message move to a second line?',194:'When the fifth party slot is occupied, the target gets its own line so the HUD leaves the full name visible.',
196:'The English text, fonts and menu code use additional banks. The resulting',197:'4 MiB image',198:'has the checksum shown above.',200:'Check the source revision and both checksums. Start Mesen with the patched ROM and try a fresh boot.',
201:'Where can I find the matching build?',202:'Use the download on this page. For questions about mirrors, the template lists the Game Translate contact at',204:'. The download contains the patch and its readme.',
207:'Share the release page',208:'The release page keeps the patch, version and checksums together.',209:'Download the BPS',210:'and its readme from the release page. Check the',211:'source checksum',212:'before applying it.',213:'Link to this page',214:'when directing another player to the release.',215:'The public archive contains the BPS and English instructions. Supply your own Japanese Rev 1 dump.',216:'When reporting a problem seen in a video or stream, include the patch version and the point in the game.',217:'For hosting inquiries, the site contact is',219:'.',
223:"Sword World SFC 2 localization project. Font artwork by the Lil' Manster translation team.",225:'T&E Soft / Group SNE, 1994',226:'v0.23 · November 21, 2026 · battle layout and price alignment',228:'Enjoying Sword World in English?',234:'⬇ [patch_label] v0.23'}
slots.update({
    77:' with ',81:' or ',91:'and select',111:'among its commands.',
    128:' then ',148:' without a copier header. The clean dump is 2,097,152 bytes.',
    202:'Use the download on this page for the matching version. For hosting inquiries, contact Game Translate at',
})
src=(T/'2_patch_post/post.html').read_text('utf8')
# The archive starts with a clipped editing comment inside a duplicate style opener.
# Keep the intact second root/style block. With the prefix present the first CSS rule is swallowed.
prefix='<div id="gt-release">'
if src.lstrip().startswith(prefix+'\n<style> as it is;'):
    assert src.count(prefix)==2
    src=src[src.rindex(prefix):]
assert 'oni-english-patch-featured' not in src and src.count('href="[patch_url]"')==2
class Slots(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False);self.i=0;self.style=False;self.edits=[]
    def handle_starttag(self,tag,attrs):
        if tag=='style':self.style=True
    def handle_endtag(self,tag):
        if tag=='style':self.style=False
    def handle_data(self,data):
        if self.style or not data.strip():return
        if self.i in slots:
            line,col=self.getpos()
            pos=starts[line-1]+col+len(data)-len(data.lstrip())
            self.edits.append((pos,pos+len(data.strip()),escape(slots[self.i],quote=False)))
        self.i+=1
starts=[0]+[m.end() for m in re.finditer('\n',src)]
p=Slots();p.feed(src);assert p.i==241 and len(p.edits)==len(slots)
post=src
for a,b,replacement in reversed(p.edits):post=post[:a]+replacement+post[b:]
def subst(old,new,count=1):
    global post
    assert post.count(old)==count,(old,post.count(old),count)
    post=post.replace(old,new)
for a,b in [('','hub'),('complete-walkthrough/','walkthrough'),('missables/','missables'),('karma/','battle'),('secrets/','market')]:
    subst('href="/guides/bakumatsu-kourinden-oni/'+a+'"','href="'+url(b)+'"')
photos=[('title','title','Sword World SFC 2 title screen'),('dialogue','dialogue','Plum speaking at the harbor wall'),('auto-battle','battle-mode','Text Battle in the Battle Mode menu'),('area-map','harbor','Party standing on the harbor walkway'),('status','creation','Available skills and XP during character creation'),('item-shop','guild',"Talk and purchase options at the Mages' Guild")]
soup=BeautifulSoup(src,'html.parser')
for img,(old,label,alt) in zip(soup.select('.shots img'),photos,strict=True):
    subst(img['src'],UPLOAD+'sw2-english-patch-'+label+'.png')
    pattern=r'(src="'+re.escape(UPLOAD+'sw2-english-patch-'+label+'.png')+r'"[^>]+?alt=")[^"]*(")'
    post,n=re.subn(pattern,lambda m:m[1]+alt+m[2],post);assert n==1
assert re.findall(r'\[(?:/?if_\w+|patch_\w+)\]',post)==re.findall(r'\[(?:/?if_\w+|patch_\w+)\]',src)
def structure(text):
    return [(n.name,tuple(n.get('class',[])),n.get('id'),n.get('style')) for n in BeautifulSoup(text,'html.parser').find_all()]
assert structure(src)==structure(post)
(P/'post.html').write_text(post,'utf8')
assert hashlib.sha1((R/BPS).read_bytes()).hexdigest()=='e54b404bad9aa0788a09b60143bd69b74e36b44f'
with ZipFile(P/'media'/PATCHZIP,'w',ZIP_DEFLATED) as z:
    z.write(R/BPS,BPS);z.write(P/'README.txt','README.txt')
