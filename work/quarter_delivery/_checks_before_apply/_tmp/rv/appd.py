import sys,json,urllib.request,re,time
sys.stdout.reconfigure(encoding='utf-8')
for a in sys.argv[1:]:
    u=f"https://store.steampowered.com/api/appdetails?appids={a}&l=schinese&cc=CN"
    try:
        d=json.loads(urllib.request.urlopen(u,timeout=20).read().decode('utf-8'))[a]
        if not d.get('success'): print('==',a,'no success'); continue
        x=d['data']; s=re.sub('<[^>]+>',' ',x.get('short_description',''))+' '+re.sub('<[^>]+>',' ',x.get('about_the_game',''))
        cn=list(dict.fromkeys(re.findall(r'《[^》]{1,40}》',s)))[:8]
        print('==',a,x['name'],'| dev:',x.get('developers'),'| pub:',x.get('publishers'),'| 《》:',cn,'| desc:',s.strip()[:120])
    except Exception as e: print('==',a,'ERR',e)
    time.sleep(1)
