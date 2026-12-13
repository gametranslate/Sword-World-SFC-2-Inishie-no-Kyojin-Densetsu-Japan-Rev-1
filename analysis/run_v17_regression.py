"""Exact-build regression queue, all actions use isolated probe basenames.

Existing route definitions are reused without running historical finalizers.
Pass group names after the prefix to select shops, guild, menus, help, options.
"""
from pathlib import Path
import subprocess,sys
R=Path(__file__).resolve().parents[1]
prefix=sys.argv[1];groups=set(sys.argv[2:])
plans={
 'shops': [('run_v17_shops.py','arms goods'),
           ('run_v17_matrix.py','dagger sword1 sword2 axe spear blunt bow arrows shield armor')],
 'guild': [('run_v16_more.py','buyitems buystaff buyrunes'),
           ('run_v16_final.py','heartdone runedone staffdone guildcancel')],
 'menus': [('run_v17.py','save history discard help exit'),
           ('run_v16.py','guild world saveyes'),
           ('run_v16_final.py','formation discardfull magic'),
           ('run_v16_verify.py','equipmulti discardno discardback savefixture reloadfixture'),
           ('run_v11_regressions.py','status equipment examinecancel walk')],
 'help': [('run_v11_regressions.py','skills race'),
          ('run_v17_attributes.py','attributes')],
 'options': [('run_v11_options.py','speed display battleoptions')],
 'creation': [('run_v11_regressions.py','boot dice skillbase creation_skills')],
}
for group,steps in plans.items():
 if groups and group not in groups:continue
 for script,args in steps:
  subprocess.run([sys.executable,'-X','utf8',str(R/'analysis'/script),prefix,*args.split()],cwd=R,check=True)
