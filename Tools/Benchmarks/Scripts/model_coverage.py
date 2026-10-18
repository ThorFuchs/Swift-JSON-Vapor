#!/usr/bin/env python3
"""Audit every local DTO property against the pinned original Twitter input; no network."""
import hashlib,json,math,re
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).absolute().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 source=ROOT/'Sources/BenchmarkCore/Models.swift';models={}
 for name,body in re.findall(r'public struct (\w+): Codable, Equatable\s*\{([^}]*)\}',source.read_text()):
  fields={}
  for names,type_,optional in re.findall(r'public let ([\w`, ]+):\s*(\[\w+\]|\w+)(\?)?',body):
   for field in names.split(','):fields[field.strip().strip('`')]=type_+optional
  assert fields,name;models[name]=fields
 path=ROOT/'Fixtures/twitter.json';expected=next(r for r in json.loads((ROOT/'Fixtures/IDENTITIES.json').read_text())['fixtures'] if r['file']=='twitter.json')
 data=path.read_bytes();assert len(data)==expected['size_bytes'] and sha(path)==expected['sha256']
 assert hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()==expected['git_blob_sha1']
 document=json.loads(data);counts=Counter();ignored={};optional_null=Counter();decoded_fields=0
 def visit(value,type_,path):
  nonlocal decoded_fields
  if type_.endswith('?'):
   if value is None:optional_null[path]+=1;return
   type_=type_[:-1]
  if type_.startswith('['):
   assert type(value) is list,path
   for item in value:visit(item,type_[1:-1],path+'[]')
  elif type_ in {'String','Int64','Int','Bool','Double'}:
   expected_type={'String':str,'Int64':int,'Int':int,'Bool':bool,'Double':float}[type_]
   assert type(value) is expected_type,(path,type(value),expected_type)
   if type_ in {'Int64','Int'}:assert -(2**63)<=value<2**63,path
   if type_=='Double':assert math.isfinite(value),path
  else:
   assert type(value) is dict and type_ in models,path;counts[type_]+=1
   unknown=Counter(key for key in value if key not in models[type_]);ignored.setdefault(type_,Counter()).update(unknown)
   for field,field_type in models[type_].items():
    assert field in value or field_type.endswith('?'),(path,field)
    decoded_fields+=1;visit(value.get(field),field_type,type_+'.'+field)
 visit(document,'TwitterResponse','TwitterResponse')
 report={'status':'passed','workload':'local original-twitter projection, not established historical reproduction','model_source':'Sources/BenchmarkCore/Models.swift','model_sha256':sha(source),'fixture':expected,'declared_models':models,'observed_object_counts':dict(counts),'decoded_field_visits':decoded_fields,'ignored_observed_fields':{name:dict(c) for name,c in ignored.items()},'optional_nil_visits':dict(optional_null),'policies':{'unknown_fields':'ignored only at modeled object boundaries; entire unknown subtrees omitted from DTO, every peer gets identical full source bytes','optional':'absent/null -> nil; common synthesized model encoding omits nil','strings':'preserve decoded UTF8 in consumption; timestamps/URLs stay String','numbers':'IDs/counts Int64, indices Int on native ARM64, completed_in finite Double projection','coverage':'All declared model properties audited; not complete original JSON field coverage or byte coverage'}}
 (ROOT/'MODEL_COVERAGE.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n');print(json.dumps({'status':'passed','modeled_statuses':counts['TwitterStatus'],'decoded_field_visits':decoded_fields,'models':len(models),'model_sha256':report['model_sha256']},indent=2))
if __name__=='__main__':main()
