import json,sys,re,pathlib
sys.stdout.reconfigure(encoding="utf-8")
d=json.load(open('work/extract/taketwo/facts.json',encoding='utf-8'))['facts']
for i,f in enumerate(d):
    if f['file'].split('_')[1]!='transcript': continue
    t=pathlib.Path('work/text/taketwo',f['file']).read_text(encoding='utf-8')
    pos=t.find(f['quote'])
    print(i,f['m'],f['q'],f['kind'],f['raw'],f['file'][:6],'pos',pos,'len',len(t))
    print('   ',t[max(0,pos-330):pos+len(f['quote'])+120].replace('\n',' '))
