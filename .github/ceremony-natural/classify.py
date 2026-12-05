import json, os, re
from pathlib import Path
root = Path(os.environ['RUNNER_TEMP']); proof = root/'natural-evidence'; proof.mkdir(exist_ok=True)
fp = proof/'flows.jsonl'; rows = [json.loads(x) for x in fp.read_text().splitlines() if x.strip()] if fp.exists() else []
rc_file = root/'shard.rc'; rc = int(rc_file.read_text()) if rc_file.exists() else None
shard = root/'shard.log'; log = re.sub(chr(27)+re.escape('[')+'[0-9;]*m','',shard.read_text(errors='replace')) if shard.exists() else ''
target = 'keeps remote-access completion compact and actions reachable after the real ceremony'
target_red = any('×' in s and target in s for s in log.splitlines())
results = {}; failed=[]; weak=[]
for r in rows:
    results.setdefault(r['sample'],[]).append(r['flow']); tr=r['trace'] or {}; ev=tr.get('events',[])
    if not r['passed']: failed.append(r)
    elif not (tr.get('authority') == ['account_link_code','check_name','prepare','commit'] and any(e['kind']=='click' and e.get('continueButton') and e['targetButton']==e['continueButton'] and e.get('trusted') for e in ev) and any(e['kind']=='handler-entry' and e.get('guard') is False and e.get('settled') is False for e in ev)):
        weak.append([r['sample'],r['flow']])
reps = int(os.environ['CEREMONY_REPETITIONS']); full = set(results)==set(range(1,reps+1)) and all(sorted(f)==[1,2] for f in results.values())
verdict = 'password-timeout' if any(r['passwordTimeout'] for r in failed) else 'other-target-failure' if failed or target_red else 'pass' if full and not weak and rc is not None else 'incomplete'
summary = {'verdict':verdict,'lane':int(os.environ['CEREMONY_LANE']),'run':os.environ['GITHUB_RUN_ID'],'attempt':os.environ['GITHUB_RUN_ATTEMPT'],'head':os.environ['GITHUB_SHA'],'testBlob':'92c43efc1b9a0dfa1f3ace0979bf19b396b57086','completedBothFlows':sum(sorted(f)==[1,2] and not any(x['sample']==k for x in failed) for k,f in results.items()),'observedFlows':len(rows),'failedFlows':[[r['sample'],r['flow'],r.get('location')] for r in failed],'missingPositiveControls':weak,'shardExit':rc,'targetRed':target_red}
(proof/'summary.json').write_text(json.dumps(summary)); print(json.dumps(summary))
