import sys,json,urllib.request,urllib.parse,time
sys.stdout.reconfigure(encoding='utf-8')
terms=sys.argv[1:]
for t in terms:
    u="https://store.steampowered.com/api/storesearch/?term="+urllib.parse.quote(t)+"&l=schinese&cc=CN"
    try:
        d=json.loads(urllib.request.urlopen(u,timeout=20).read().decode('utf-8'))
        print('==',t); [print('  ',x['id'],x['name']) for x in d.get('items',[])[:5]]
    except Exception as e: print('==',t,'ERR',e)
    time.sleep(0.5)
