import json,sys
for path in sys.argv[1:]:
 rows=json.load(open(path))
 print(path,len(rows),[r for r in rows if 'skip' in r])
 for m in ('voice','full'):
  for method,field in [('decision','refined'),('strict','interval'),('decision','contextual')]:
   if field=='contextual' and not any(field in row for row in rows): continue
   r=[x for x in rows if x.get('mode')==m and x[method]=='review']
   hits=[x for x in r if x['correct'] and max(abs(a-b) for a,b in zip(x[field],x['expected']))<=.4]
   print(m,field,'correct work, timed, wrong present, wrong absent',sum(x['correct'] for x in r),len(hits),sum(x['present'] and not x['correct'] for x in r),sum(not x['present'] for x in r))
