#!/usr/bin/env python3
"""Summarize eligible raw measured rows only, using explicit nearest-rank quantiles."""
import argparse,collections,hashlib,json,math
from pathlib import Path

def main():
 ap=argparse.ArgumentParser();ap.add_argument('raw',type=Path);ap.add_argument('--output',type=Path,required=True);args=ap.parse_args()
 rows=[json.loads(line) for line in args.raw.read_text().splitlines()];header=next(row for row in rows if row['kind']=='run');complete=rows[-1]
 assert header['mode']=='measure' and header['measurement_executed'] and complete['kind']=='completion' and complete['measurement_executed'] and complete['status']=='passed'
 assert not any(row.get('status')=='failed' for row in rows),'Preserve/report failure; never summarize selected successes'
 groups=collections.defaultdict(list)
 for row in rows:
  if row['kind']=='raw':
   assert row['status']=='eligible' and row['duration_nanoseconds']>=0 and row['observed']['checksum']
   groups[(row['lane'],row['fixture'],row['peer'])].append(row)
 assert groups
 results=[]
 for key,records in sorted(groups.items()):
  samples=[r for r in records if r['phase']=='sample'];warmups=[r for r in records if r['phase']=='warmup']
  assert len(samples)==header['rounds']*header['samples_per_peer_per_round'] and len(warmups)==header['rounds']*header['warmups_per_peer_per_round']
  assert len({r['observed']['checksum'] for r in records})==1
  values=sorted(r['duration_nanoseconds'] for r in samples);q=lambda p:values[math.ceil(p*len(values))-1]
  results.append({'lane':key[0],'fixture':key[1],'peer':key[2],'samples':len(samples),'warmups':len(warmups),'p50_nanoseconds':q(.5),'p90_nanoseconds':q(.9),'q25_nanoseconds':q(.25),'q75_nanoseconds':q(.75),'min_nanoseconds':min(values),'max_nanoseconds':max(values),'outliers_removed':0})
 report={'status':'measured-summary','raw_sha256':hashlib.sha256(args.raw.read_bytes()).hexdigest(),'quantile_rule':'nearest-rank sorted[ceil(p*n)-1], no interpolation','unit':'elapsed wall-clock nanoseconds','rows':results,'no_CPU_allocations_HTTP_or_historical_inference':True}
 assert not args.output.exists();args.output.write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()
