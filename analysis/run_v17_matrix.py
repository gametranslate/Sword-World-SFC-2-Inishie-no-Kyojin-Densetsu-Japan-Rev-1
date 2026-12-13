"""Sequential exact-ROM menu matrix with declared isolated CPU shop fixture."""
exec((__import__('pathlib').Path(__file__).with_name('run_v17_shops.py')).read_text().split('base=[(100,')[0])
shop=f'analysis/{PREFIX}_arms/checkpoint.mss'
categories={'dagger':[], 'sword1':['right'], 'sword2':['right','right'],
 'axe':['down'], 'spear':['right','down'], 'blunt':['right','right','down'],
 'bow':['down','down'], 'arrows':['right','down','down']}
for name,moves in categories.items():
    seq=[(100,'a')]+[(300+i*100,b) for i,b in enumerate(moves)]
    t=400+len(moves)*100;seq.append((t,'a'))
    seq += [(t+350+100*i,'down') for i in range(13)]
    seq += [(t+1800,'up'),(t+1950,'up'),(t+2150,'a'),(t+2500,'right'),
            (t+2750,'down'),(t+2950,'a'),(t+3250,'b'),(t+3500,'b'),
            (t+3750,'b'),(t+4000,'b')]
    run(name,t+4300,dict(load_state=shop,input=ev(seq)),obs)
for name,downs in [('shield',1),('armor',2)]:
    seq=[(100+100*i,'down') for i in range(downs)]+[(400,'a')]
    seq += [(800+i*150,'down') for i in range(8)]
    seq += [(2200,'a'),(2600,'right'),(2900,'down'),(3200,'b'),(3500,'b'),(3800,'b')]
    run(name,4100,dict(load_state=shop,input=ev(seq)),obs)
run('historytext',3000,dict(load_state=state,input=ev([(100,'a'),(500,'b'),(800,'x'),(1000,'right'),(1150,'down'),(1350,'a'),(1550,'down'),(1700,'down'),(1900,'a'),(2300,'up'),(2600,'b')])),obs)
run('itemsagain',2600,dict(load_state=state,input=ev([(100,'x'),(300,'a'),(800,'a'),(1200,'b'),(1500,'b'),(1800,'a'),(2200,'b')])),obs)
run('crystalcost',3300,dict(load_state=state,input=ev([(100,'x'),(300,'down'),(500,'a'),(800,'down'),(1050,'a'),(1400,'a'),(1800,'a'),(2200,'left'),(2500,'right'),(2900,'b')])),obs)
