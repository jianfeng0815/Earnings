import sys,json,urllib.request,urllib.parse,time
sys.stdout.reconfigure(encoding='utf-8')
for t in sys.argv[1:]:
    u="https://displaycatalog.mp.microsoft.com/v7.0/productFamilies/autosuggest?market=CN&languages=zh-CN&productFamilyNames=Games,Apps&query="+urllib.parse.quote(t)
    try:
        d=json.loads(urllib.request.urlopen(u,timeout=20).read().decode('utf-8'))
        print('==',t)
        for r in d.get('Results',[]):
            for p in r.get('Products',[])[:5]: print('  ',p.get('ProductId'),p.get('Title'))
    except Exception as e: print('==',t,'ERR',e)
    time.sleep(0.5)
