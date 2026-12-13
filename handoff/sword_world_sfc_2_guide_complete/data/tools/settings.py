from pathlib import Path
import sys
D=Path(__file__).resolve().parents[1]
OUT=D.parent
G=OUT/'1_guide'
P=OUT/'2_patch_post'
# Build arguments: project directory followed by the extracted Oni template root.
R=Path(sys.argv[1]).resolve()
T=Path(sys.argv[2]).resolve()
SLUG='sword-world-sfc-2'
BASE='/guides/'+SLUG+'/'
PATCH='/translations/'+SLUG+'-english-patch/'
UPLOAD='/wp-content/uploads/2026/11/'
GAME='Sword World SFC 2'
JP='ソード・ワールドSFC2 いにしえの巨人伝説'
BPS='SwordWorld2-English-v0.23-battle-layout-humanQA.bps'
PATCHZIP='Sword-World-SFC-2-English-v0.23.zip'
PAGES=[
 ('hub','1-hub.html',SLUG,'Guide Hub','Plan your trip west from Oran. Find the scenario walkthrough, route choices, battle controls and black market prices for the v0.23 English patch.'),
 ('walkthrough','2-complete-walkthrough.html','complete-walkthrough','Complete Walkthrough','Follow 27 scenarios from Oran to the Fallen Giant, with directions at the flooded river, border fork, Dudent caves and elemental labyrinth.'),
 ('missables','3-missables.html','missables','Choices and Missables','See when to save at the Zain border and Romarl arena, what each decision changes, and how the two accounts of Arvel’s future differ.'),
 ('battle','4-battle.html','battle','Battle Guide','Choose a battle display, read the turn order from portraits, position a fighter, spend MP and understand the two defenses under Wait.'),
 ('market','5-black-market.html','black-market','Black Market','Look up prices in Gamel, assemble Muzzle’s gifts and identify the two horns at Nateira’s stall.'),
]
def url(key):
    if key=='patch':return PATCH
    page=next(p for p in PAGES if p[0]==key)
    return BASE if key=='hub' else BASE+page[2]+'/'
for path in [G/'preview',G/'og',P/'media']:(path).mkdir(parents=True,exist_ok=True)
