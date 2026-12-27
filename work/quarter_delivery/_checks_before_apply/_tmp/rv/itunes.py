import sys,json,urllib.request,urllib.parse,time
sys.stdout.reconfigure(encoding='utf-8')
for cc in ['cn','tw']:
  for t in sys.argv[1:]:
    u="https://itunes.apple.com/search?entity=software&limit=5&country="+cc+"&term="+urllib.parse.quote(t)
    try:
        d=json.loads(urllib.request.urlopen(u,timeout=20).read().decode('utf-8'))
        print('==',cc,t); [print('  ',x['trackId'],x['trackName'],'|',x.get('sellerName')) for x in d.get('results',[])]
    except Exception as e: print('==',cc,t,'ERR',e)
    time.sleep(1)
