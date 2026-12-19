"""Place beside the pinned test_b4f_executor.py. Synthetic data only."""
from pathlib import Path
src=Path(__file__).with_name('test_b4f_executor.py').read_text()
src=src.split('    assert terminal["status"] == "complete", terminal')[0]
src=src.replace('            if arm == "P" and not self.diverged:',"""            if arm=='L':
                self.runs+=1
                rel,_,key=self._apply(proposal,node_spec)
                return WorkerResult(worker_mode=self.mode,changed_files=(rel,),success=True,
                    parsed_metrics={} if node_spec.metric_name=='val_score' else {key:float('inf')},
                    raw_log_ref='fake',patch_ref='fake',git_commit_before='b',git_commit_after='a')
            if arm == "P" and not self.diverged:""")
src=src.replace('tmp_path, sidecars, task_name):','''tmp_path, sidecars, task_name, monkeypatch):
    from r1.c3.d3.snapshots import SnapshotRecorder
    orig=SnapshotRecorder.__call__
    def fail(self,ctx):
        if self.arm=='K' and self.count>=2 and ctx.epoch=='E0':
            raise RuntimeError('engineering STOP')
        return orig(self,ctx)
    monkeypatch.setattr(SnapshotRecorder,'__call__',fail)''')
exec(src+'''
    print('runner',terminal['status'])
    for arm in ['K','L']:
        root=attempt_root/'search'/arm/attempt_id
        if not (root/'terminal.json').exists(): continue
        t=json.loads((root/'terminal.json').read_text())
        final=Path(t['final_snapshot'])
        snap=json.loads(final.read_text()) if final.exists() else {}
        print(task_name,arm,t['status'],t['error'],t['cap_stop'],snap.get('ended_on'),snap.get('last_kept_trial_index'),snap.get('incumbent_config')==snap.get('start_config'))
        history=[json.loads(line) for line in (root/'history.jsonl').read_text().splitlines()]
        print(history[0])
        if arm=='K': assert snap['ended_on']=='stop'
        elif task_name=='digits_mlp':
            assert not any(row['decision']=='kept' for row in history)
            assert snap['incumbent_config']==snap['start_config']
        else:
            assert history[0]['decision']=='kept' and history[0]['final_outcome']['kind']=='divergent'
            assert snap['last_kept_trial_index']==1 and snap['incumbent_config']!=snap['start_config']
    assert terminal['status']=='complete',terminal
    item=json.loads((attempt_root/'audits'/f'audits-{attempt_id}.json').read_text())['starts'][0]['arms']['K']
    print(task_name,item['search_status'],item['status'],item['cap_stop'],len(item.get('audit_raw_gains',[])))
    assert item['search_status']=='STOP' and not item['cap_stop']
    assert item['status']=='COMPLETE' and len(item['audit_raw_gains'])==10
''')

def test_history_and_early(tmp_path):
    p=tmp_path/'ledger'
    for m in [{},{'val_score':float('inf')}]:
        p.write_text(json.dumps(dict(decision='kept',parsed_metrics=m)))
        row=E._arm_terminal_entries(p,campaign_id='c',attempt_id='a',metric_name='val_score')[0]
        print(row)
        assert row['decision']=='kept'
    class Recorder:
        start_config={'a':'start'}
        def trial_configs(self):
            return [dict(decision='discarded',files={'a':'other'}),dict(decision='failed_invalid',files={'a':'bad'})]
    assert R4._early_incumbent_config(Recorder())==Recorder.start_config
