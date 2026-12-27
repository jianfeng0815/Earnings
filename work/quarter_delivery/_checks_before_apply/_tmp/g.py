import sys; sys.stdout.reconfigure(encoding="utf-8")
import sys,re,pathlib
slug,sub,pg,pat,w=sys.argv[1],sys.argv[2],int(sys.argv[3]),sys.argv[4],int(sys.argv[5])
fs=[f for f in pathlib.Path('work/text/'+slug).glob('*.txt') if sub in f.name]
assert len(fs)==1,fs
t=fs[0].read_text(encoding='utf8')
p=re.split(r"^=== PAGE (\d+) ===.*$",t,flags=re.M);d={int(p[j]):p[j+1] for j in range(1,len(p)-1,2)}
s=d[pg]
for m in re.finditer(pat,s): print('>>',s[max(0,m.start()-w):m.end()+w].replace('\n',' // '));print()
