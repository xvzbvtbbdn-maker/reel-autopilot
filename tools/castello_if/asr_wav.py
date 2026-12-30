import sys,importlib.util,json,re
sys.path.insert(0,'/home/claude/v5'); sys.path.insert(0,'/home/claude/v5/specs')
import voice5 as V
for spec in sys.argv[1:]:
    sp=importlib.util.spec_from_file_location("spec",spec); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m); S=m.SPEC
    tim=json.load(open(S["work"]+"/timing.json")); x=V.load(S["work"]+"/mix.wav"); print("==",S["stem"])
    for b in tim["beats"]:
        ws=V.asr_words(x[int(max(0,b["t0"]-0.08)*48000):int((b["t1"]+0.10)*48000)])
        ref=V.norm_words(re.sub(r"\s+"," ",S["lines"][b["key"]].replace("|"," ").replace("^",""))); hyp=V.norm_words(" ".join(w for w,_,_ in ws)); e,_=V.wer(ref,hyp)
        print(f"{b['key']:5s} {1-e:4.0%} | {' '.join(w for w,_,_ in ws)}")
