import sys, json
sys.path.insert(0,'tools')
import hy4_rollout as R, hy4_verify as V
N=12
for k in range(N):
    st=R.one('square','2026Q3','facts',retries=0)
    u,a,src,raw=V.load('square','2026Q3','facts')
    catalog=[f for f in a.get('facts',[]) if f.get('m')=='units_catalog']
    print('attempt',k,st,'catalog',catalog,flush=True)
    if st.get('state')=='ok' and catalog: break
print('DONE',flush=True)
