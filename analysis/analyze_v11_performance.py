"""Matched input/renderer timings and native-arrow ownership from saved frames.

Frames are SNES emulated frames, independent of emulator fast-forward FPS.
Keep every scanned frame locally; ship hashes and representative images.
"""
from pathlib import Path
import csv,json,hashlib
from collections import Counter,deque
from PIL import Image
import numpy as np
R=Path(__file__).resolve().parents[1]
SHA='6e8889cbd0f1a7fafd501aaf1ec072eb5155adc2'

def rows(tag):
    rs=list(csv.DictReader((R/'analysis'/tag/'performance.tsv').open(),delimiter='\t'))
    # Loading a checkpoint restarts the local frame counter. The first input
    # can be logged during initial ROM startup: keep only loaded-state clocks.
    first=next(int(r['clock']) for r in rs if r['event']=='8090BF')
    first_input=max(int(r['clock']) for r in rs if r['event']=='input-x' and int(r['clock'])<first)
    return [dict(r,frame=int(r['frame']),clock=int(r['clock'])) for r in rs if int(r['clock'])>=first_input]

def timing(tag):
    rs=rows(tag);result=[]
    for i,r in enumerate(rs):
        if not r['event'].startswith('input-'):continue
        f=r['frame'];future=rs[i+1:]
        if f in [100,650,1600,2250,3200,3400,3600,3800]:
            clear=next(t for t in future if t['event']=='8090BF')
            hud=next(t for t in future if t['event']=='82E44D' and t['clock']>clear['clock'])
            result.append(dict(kind='clear_to_hud_upload',input_frame=f,frames=hud['frame']-clear['frame']))
        if f in [2600,2750,2900,3050]:
            end=next(t for t in future if t['event']=='82B3EA')
            commit=next(t for t in future if t['event']=='82E578' and t['clock']>end['clock'])
            # A second VBlank publishes the new tilemap after the new glyphs.
            result.append(dict(kind='input_to_help_text_rendered',input_frame=f,frames=end['frame']-f))
    return result

def arrows(tag,pattern):
    folder=R/'analysis'/tag;records=[];bad=[]
    files=sorted(folder.glob(pattern))
    template=np.array(Image.open(R/'analysis/v11f_battleoptions/transition-00110.png').convert('RGB'))[16:32,16:24]
    mask=np.any(template!=[33,49,57],axis=2)
    points=np.argwhere(mask)
    for p in files:
        a=np.array(Image.open(p).convert('RGB'));found=[]
        # Native cursor positions are tile-aligned, with two tile rows.
        # Examine all left-panel positions, including positions left behind
        # by the old transition code. HUD is deliberately outside this scope.
        for x in range(8,168,8):
            for y in range(8,208,8):
                py,px=points[0]
                if not np.array_equal(a[y+py,x+px],template[py,px]):continue
                if not np.array_equal(a[y+points[:,0],x+points[:,1]],template[mask]):continue
                # The full arrow must belong to a visible native panel. Its
                # unobstructed backdrop above/below must be one flat color.
                bg=a[y,x]
                # A cleared arrow tile can itself be flat even when orphaned.
                # Require its backdrop to connect to a panel-sized region,
                # rather than accepting the isolated 8x16 erase rectangle.
                same=np.all(a==bg,axis=2);queue=deque([(x,y)]);seen={(x,y)}
                minx=maxx=x;miny=maxy=y;owned=False
                while queue:
                    xx,yy=queue.popleft()
                    minx=min(minx,xx);maxx=max(maxx,xx);miny=min(miny,yy);maxy=max(maxy,yy)
                    if len(seen)>=256 and maxx-minx>=24 and maxy-miny>=24:
                        owned=True;break
                    for nx,ny in ((xx-1,yy),(xx+1,yy),(xx,yy-1),(xx,yy+1)):
                        if 0<=nx<176 and 0<=ny<a.shape[0] and (nx,ny) not in seen and same[ny,nx]:
                            seen.add((nx,ny));queue.append((nx,ny))
                found.append(dict(x=x,y=y,panel_backdrop=owned))
                if not owned:bad.append(dict(image=p.name,x=x,y=y))
        records.append(dict(image=p.name,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),arrows=found))
    assert records
    return dict(frames=len(records),arrows=sum(len(x['arrows']) for x in records),orphans=bad,records=records)

def visible_timings(tag):
    folder=R/'analysis'/tag;result=[]
    # Regions contain the newly selected text, without a blinking arrow or
    # moving map sprites. The target is an actual screenshot 100 frames later.
    for f,box in [(100,(24,16,168,64)),(650,(24,16,168,104)),
                  # Help categories have three rows, labels at x32, arrow
                  # at x24. Exclude both its blink and the map below y64.
                  (1600,(32,16,168,64)),(2250,(24,16,168,64))]+[(f,(24,16,168,64)) for f in (2600,2750,2900,3050)]:
        target=Image.open(folder/f'frame-{f+100:05d}.png').convert('RGB').crop(box).tobytes()
        found=[]
        for n in range(f,f+101):
            if Image.open(folder/f'frame-{n:05d}.png').convert('RGB').crop(box).tobytes()==target:found.append(n)
        assert found and found[0]>f,(tag,f)
        result.append(dict(input_frame=f,frames=found[0]-f,region=box,reference_frame=f+100,first_visible_frame=found[0]))
    return result

def main():
    base='v11base_help';current='v11f_helpperf'
    assert json.loads((R/f'analysis/{current}/run.json').read_text())['sha1']==SHA
    before=timing(base);after=timing(current)
    paired=[dict(a,before=b['frames'],after=a['frames']) for a,b in zip(after,before)]
    assert len(before)==len(after)==12
    assert all(a['kind']==b['kind'] and a['input_frame']==b['input_frame'] for a,b in zip(after,before))
    vb=visible_timings(base);va=visible_timings(current)
    visible=[dict(input_frame=a['input_frame'],before=b['frames'],after=a['frames'],region=a['region'],reference_frame=a['reference_frame'],before_first_visible=b['first_visible_frame'],after_first_visible=a['first_visible_frame']) for a,b in zip(va,vb)]
    checks={}
    for tag,pattern in [(base,'frame-*.png'),(current,'frame-*.png')]+[(f'v11f_{t}','transition-*.png') for t in ['speed','display','battleoptions']]:
        checks[tag]=arrows(tag,pattern)
    # Retain pixel diagnostics even on failure. Human visual review is separate.
    result=R/'analysis/v11f_arrow_scan.json'
    result.write_text(json.dumps(checks,indent=2),'utf8')
    evidence=[str(result.relative_to(R)).replace('\\','/'),'analysis/analyze_v11_performance.py']
    for tag in [base,current]:evidence += [f'analysis/{tag}/{n}' for n in ['run.json','performance.tsv']]
    # Ship the reference and the two frames straddling each visible update,
    # allowing the reported pixel comparison to be checked independently.
    for tag,measurements in [(base,vb),(current,va)]:
        for sample in measurements:
            for n in {sample['reference_frame'],sample['first_visible_frame']-1,sample['first_visible_frame']}:
                evidence.append(f'analysis/{tag}/frame-{n:05d}.png')
    evidence=sorted(set(evidence))
    summary={tag:{k:v for k,v in data.items() if k!='records'} for tag,data in checks.items()}
    status='PASS' if all(x['after']<x['before'] for x in paired) and all(not v['orphans'] for k,v in checks.items() if k!=base) else 'FAIL'
    report=dict(status=status,release_sha1=SHA,baseline_sha1='9886789fac7d2b2e4fc0d97358d0e03cc18f84e2',
        timings=paired,visible_timings=visible,arrow_scans=summary,evidence_files=evidence,
        scope='Matched native input schedules. Internal render timing excludes final DMA waits; visible_timings independently compares actual screenshot text regions. Arrow scan tests native right-arrow pixels and connected panel backdrop; explicit visual review recorded separately.')
    (R/'reports/options_v11_performance.json').write_text(json.dumps(report,indent=2),'utf8')
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
