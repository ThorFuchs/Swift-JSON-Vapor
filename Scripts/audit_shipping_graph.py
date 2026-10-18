#!/usr/bin/env python3
"""Inspect actual Debug shipping objects, not benchmark manifests or source intent."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).absolute().parents[1]
OUT = ROOT / '.qualification/V0_5'
scratch = OUT / 'lanes/root/scratch'
lists = list((scratch / 'out/Intermediates.noindex').glob(
    'Swift-JSON-Vapor.build/Debug/JSONVapor-product-p.build/Objects-normal/*/JSONVapor.LinkFileList'))
assert len(lists) == 1, lists
link_list = lists[0]
objects = [Path(line.strip()) for line in link_list.read_text().splitlines() if line.strip()]
assert objects and all(path.is_file() for path in objects)
targets = []
for obj in objects:
    module = obj.with_suffix('.swiftmodule')
    foreign = not module.exists()
    directories = list((scratch / 'checkouts').glob('*/Sources/' + obj.stem))
    extensions = sorted({p.suffix for d in directories for p in d.rglob('*') if p.is_file()}) if foreign else []
    if foreign:
        assert any(e in extensions for e in ['.c', '.cpp', '.cc', '.S']), (obj, extensions)
    targets.append({'target':obj.stem, 'object':str(obj), 'swift_module_present':module.exists(),
                    'foreign_source_extensions':extensions})
names = [row['target'] for row in targets]
assert 'JSONVapor' in names and 'Vapor' in names and 'JSON' in names
assert not any('yyjson' in n.lower() or 'newcodable' in n.lower() for n in names)
pins = json.loads((ROOT / 'Package.resolved').read_text())['pins']
assert not any('yyjson' in p['identity'].lower() or 'newcodable' in p['identity'].lower() for p in pins)
report = {'source':'actual shipping static-library merged-object link list',
          'link_file_list':str(link_list),
          'link_file_list_sha256':hashlib.sha256(link_list.read_bytes()).hexdigest(),
          'target_count':len(targets), 'pin_count':len(pins), 'targets':targets,
          'foreign_targets':[row['target'] for row in targets if not row['swift_module_present']],
          'benchmark_peers_reachable':False,
          'scope':'macOS Debug shipping graph; platform shim names do not qualify other hosts'}
(OUT / 'shipping-link-targets-final.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({key:report[key] for key in ['target_count','pin_count','foreign_targets','benchmark_peers_reachable']},indent=2))
