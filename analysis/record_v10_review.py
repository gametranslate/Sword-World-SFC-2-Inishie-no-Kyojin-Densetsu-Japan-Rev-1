"""Record screenshots actually inspected in this revision; no automatic PASS by discovery."""
from pathlib import Path
import json,hashlib
R=Path(__file__).resolve().parents[1]
images={
 'v10b_field':['02500'],
 'v10b_partybase':['02600'],
 'v10b_status':['00900','01400','02600'],
 'v10b_signed':['01100'],
 'v10b_race':['01200','01300','01400','01500','01600','01700','01800','02300'],
 'v10f_walk':['00200','00400','00700'],
 'v10b_examinecancel':['00200','00500'],
 'v10b_magic':['00500','01000'],
 'v10d_stats':[f'selected-{i:02d}' for i in range(16)]+['06000'],
 'v10d_skills':[f'selected-{i:02d}' for i in [0,1,3,4,6,7,9,10,11,12,13,14,16]]+['06000'],
 'v10d_actors':['01000','01200','01500','01700','02000','02300','02600','03000','03300','03800'],
 'v10e_actorsreturn':['03800','04200']}
for tag,names in images.items():
 for name in names:assert (R/f'analysis/{tag}/{name}.png').is_file()
review=dict(release_sha1='9886789fac7d2b2e4fc0d97358d0e03cc18f84e2',images=images,
 groups={'baseline':['v10b_field','v10b_partybase'],
 'help':['v10d_stats','v10d_skills','v10b_race'],
 'status':['v10b_status','v10b_signed','v10d_actors'],
 'hud':['v10f_walk','v10b_examinecancel','v10b_magic','v10e_actorsreturn']},
 method='Viewed original emulator screenshots or nearest-neighbor contact sheets. Headers/options/cursors, full FE patron names, resistance symbols, numeric insets, Status pages and return paths inspected.',
 excluded={'v10a_*':'Superseded ROM SHA; never final evidence.',
 'v10b_actors':'Missed menu input entered Items instead of Status.',
 'v10b_skills/v10b_stats/v10c_skills/v10c_stats':'Scheduled short pulses missed selections; not complete Help coverage. Replaced by v10d native selection feedback route.'})
(R/'analysis/v10_reviewed_images.json').write_text(json.dumps(review,indent=2),'utf8')
