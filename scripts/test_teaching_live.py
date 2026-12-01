"""Exercise the existing teaching refresh against live sources, without edits."""
import argparse
from datetime import datetime
import json
from pathlib import Path
from zoneinfo import ZoneInfo
import teaching

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output',type=Path,default=Path('results/teaching.json'))
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    config = json.loads((root/'teaching-config.json').read_text(encoding='utf-8'))
    cached = json.loads((root/'teaching-cache.json').read_text(encoding='utf-8'))
    profile, catalogues, results = None,{},{}
    for name,url in [('profile',config['profile']),*config['catalogues'].items()]:
        try:
            listing = teaching.fetch_listing(url,is_profile=name=='profile')
            if name == 'profile':
                profile = listing
            else:
                catalogues[name] = listing
            results[name] = {'status':'ok','courses_discovered':len(listing)}
        except Exception as error:
            results[name] = {'status':'unavailable','reason':str(error)}
    today = datetime.now(ZoneInfo('Europe/Rome')).date()
    selected = teaching.select_courses(cached['courses'],profile,catalogues,config,today)
    report = {'checked':today.isoformat(),'sources':results,'courses':selected,
              'all_sources_live':all(x['status']=='ok' for x in results.values()),
              'note':'Selected courses may use cached data if a source failed; inspect each source status.'}
    args.output.parent.mkdir(exist_ok=True,parents=True)
    args.output.write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(json.dumps({'sources':results,'selected_courses':len(selected)},indent=2))

if __name__ == '__main__':
    main()
