import json,sys,importlib.util
spec=sys.argv[1]; sys.path.insert(0,'/home/claude/v5'); sys.path.insert(0,'/home/claude/v5/specs')
m=importlib.util.spec_from_file_location('s',spec); s=importlib.util.module_from_spec(m); m.loader.exec_module(s)
t=json.load(open(s.SPEC['work']+'/timing.json')); out=[]
for b in t['beats']:
    sh=s.SHOTS[b['key']]; P=b['pieces']
    for i,x in enumerate(sh):
        a=P[x[0]]['t0']; z=P[sh[i+1][0]]['t0'] if i+1<len(sh) else P[-1]['t1']
        out.append(round(a+(z-a)*0.72,2))
print(','.join(map(str,out)))
