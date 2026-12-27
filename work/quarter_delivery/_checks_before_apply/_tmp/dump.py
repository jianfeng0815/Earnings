import json,sys
sys.stdout.reconfigure(encoding='utf-8')
d=json.load(open('work/extract/sony/facts.json',encoding='utf-8'))['facts']
sub=sys.argv[1]
for i,f in enumerate(d):
    if sub in f['file']:
        print(i,f['m'],f['q'],f['kind'],f['raw'],f['factor'],f['page'],'R='+str(f.get('restated_in')) if 'restated_in' in f else '','|',f['quote'])
