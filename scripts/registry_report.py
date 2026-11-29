"""Publish compact, asset-free registry survey summaries; keep raw warehouse local."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import sqlite3

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--database',type=Path,required=True)
    p.add_argument('--audits',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();a.output.mkdir(parents=True,exist_ok=True)
    db=sqlite3.connect(f'file:{a.database.as_posix()}?mode=ro',uri=True)
    meta={k:json.loads(v) for k,v in db.execute('SELECT * FROM metadata')}
    artifacts=[]
    for name,sha in db.execute('SELECT name,sha256 FROM artifacts ORDER BY name'):
        columns=[r[1] for r in db.execute('PRAGMA table_info(mods)')]
        mods=[dict(zip(columns,row)) for row in db.execute('SELECT * FROM mods WHERE artifact=? ORDER BY mod_id',(name,))]
        artifacts.append({'artifact':name,'sha256':sha,'mods':mods})
    inventory={'schema_version':1,'metadata':meta,'artifacts':artifacts,
        'sources':db.execute('SELECT count(*) FROM sources').fetchone()[0],
        'entries_by_registry_evidence':[{'registry':r,'evidence':e,'count':n} for r,e,n in db.execute('SELECT registry,evidence,count(*) FROM entries GROUP BY registry,evidence ORDER BY registry,evidence')],
        'raw_database':{'filename':a.database.name,'sha256':hashlib.sha256(a.database.read_bytes()).hexdigest(),'bytes':a.database.stat().st_size,
            'storage':'Owner-local external evidence directory; raw configs/translations/upstream resources not published in Git',
            'complete_effective_registry':False},
        'errors':list(db.execute('SELECT * FROM errors'))}
    luck=json.loads((a.audits/'luck-witnesses.json').read_text(encoding='utf-8'))
    for provider in luck['providers']:
        provider['class_candidate_count']=len(provider['class_witnesses'])
        provider['class_witnesses']=[{k:v for k,v in row.items() if k in ('class','signals','status','javap_exit','error')} for row in provider['class_witnesses']]
    equipment=json.loads((a.audits/'equipment-candidates.json').read_text(encoding='utf-8'))
    equipment['classification_counts']=dict(Counter(r['classification'] for r in equipment['candidates']))
    equipment['provider_review_denominator']=len(artifacts)
    equipment['provider_reviews']=[{'artifact':v['artifact'],'status':'partial_candidates_only' if any(r['artifact']==v['artifact'] for r in equipment['candidates'] if 'artifact' in r) else 'unknown_no_native_material_review',
        'total_runtime_items':None} for v in artifacts]
    for filename,obj in [('inventory.json',inventory),('luck.json',luck),('equipment.json',equipment)]:
        (a.output/filename).write_bytes((json.dumps(obj,indent=2,ensure_ascii=False)+'\n').encode('utf-8'))
    db.close()
if __name__=='__main__':main()
