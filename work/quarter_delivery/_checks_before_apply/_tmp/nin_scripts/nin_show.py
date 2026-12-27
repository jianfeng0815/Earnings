import json,sys
f=json.load(open('work/extract/nintendo/facts.json',encoding='utf-8'))['facts']
key=sys.argv[1]; p=int(sys.argv[2])
for i,x in enumerate(f):
    if x["file"][:-4]==key and x["page"]==p and (len(sys.argv)<4 or x['file'].startswith(sys.argv[3])):
        print(i,x['m'],x['q'],x['kind'],x['raw'],x['factor'],x['value'],'|',x['quote'],'|',x['loc'][:70], '|R' if x.get('restated_in') else '', x.get('restated_in',''))
