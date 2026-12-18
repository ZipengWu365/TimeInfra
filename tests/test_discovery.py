"""Offline examples of review policy, stale sources, and untrusted metadata."""
from copy import deepcopy
from datetime import datetime, timedelta, timezone
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import discover_models as watch
import model_sources as upstream

NOW=datetime(2026,12,15,tzinfo=timezone.utc)
DATA={'schema':'timeinfra/catalog/3','resources':[dict(type='model',repo='amazon/chronos-2',
    revision='a'*40,url='https://huggingface.co/amazon/chronos-2',alternatives=[
        dict(repo='autogluon/chronos-2',revision='b'*40)])]}
REFS=watch.references(DATA,[dict(repo='example/tool',revision='c'*40,reason='Tool')])

def model(name,sha):
    return upstream.compact(dict(id=name,sha=sha,private=False,disabled=False,
        gated=False,tags=['license:apache-2.0'],safetensors={'total':42}))

def scan(more=()):
    base=[model(r['repo'],r['revision']) for r in REFS.values()]
    return dict(utc=NOW.isoformat(),sources={'family:test':{'records':base+list(more)}},errors={})

def run(snap,previous=None):
    return watch.reconcile(DATA,REFS,previous or {},snap)


class Discovery(unittest.TestCase):
    def test_new_even_with_all_existing_revisions_unchanged(self):
        rows=[model('amazon/chronos-3-'+size,'f'*40) for size in ('tiny','mini','small','base','large')]
        s=scan(rows)
        s['sources']['tag:overlap']=dict(records=rows)
        state,first=run(s)
        self.assertEqual(first['stats']['new_events'],{'candidate':5})
        self.assertEqual(first['stats']['verified'],3)
        _,again=run(s,state)
        self.assertEqual(again['changes'],[])
        self.assertEqual(len(again['pending']),5)

    def test_metadata_edit_cannot_move_pin(self):
        initial=deepcopy(DATA)
        state,_=run(scan())
        edit=scan()
        edit['sources']['family:test']['records'][0]['revision']='e'*40
        _,report=run(edit,state)
        self.assertEqual(report['pending'][0]['catalog_pin'],'a'*40)
        self.assertEqual(report['changes'][0]['kind'],'revision')
        self.assertEqual(DATA,initial)

    def test_exact_deferred_revision_and_mirror(self):
        state,first=run(scan())
        self.assertFalse(first['changes'])
        s=scan()
        for row in s['sources']['family:test']['records'][1:]:row['revision']='d'*40
        _,report=run(s,state)
        self.assertEqual(sorted(r['kind'] for r in report['changes']),['revision','revisit'])

    def test_licence_and_access_without_revision(self):
        state,_=run(scan())
        s=scan()
        s['sources']['family:test']['records'][0].update(gated='manual',license_tags=['other'])
        state,report=run(s,state)
        self.assertEqual(report['changes'][0]['kind'],'terms')
        self.assertIn('terms changed',report['changes'][0]['flags'])
        state,again=run(s,state)
        self.assertEqual(again['changes'],[])
        self.assertEqual(again['pending'][0]['kind'],'terms')
        self.assertEqual(run(scan(),state)[1]['changes'][0]['kind'],'terms restored')

    def test_unverified_publisher(self):
        _,report=run(scan([model('other/chronos-3-base','a'*40)]))
        self.assertEqual(report['changes'][0]['kind'],'verify publisher')

    def test_partial_check_cannot_clear_state(self):
        one=scan([model('amazon/chronos-3-base','f'*40)])
        state,_=run(one)
        broken=dict(sources={},utc=(NOW+timedelta(days=1)).isoformat(),errors={'family:test':'timeout'})
        next_state,report=run(broken,state)
        self.assertEqual(next_state['last_success'],state['last_success'])
        self.assertEqual(next_state['hub'],state['hub'])
        self.assertEqual(len(report['unknown']),3)
        self.assertEqual(len(report['pending']),1)
        self.assertIn('family:test',run(one,next_state)[1]['recovered'])

    def test_conflict_requires_review(self):
        s=scan()
        s['sources']['tag:other']=dict(records=[model('amazon/chronos-2','f'*40)])
        state,report=run(s)
        self.assertEqual(report['unknown'],['amazon/chronos-2'])
        self.assertFalse(state['last_success'])
        self.assertIn('conflict:amazon/chronos-2',report['errors'])

    def test_github_baseline_and_changes(self):
        s=scan()
        item={'id':22,'tag':'v9','url':'https://github.com/x/y/releases/tag/v9'}
        s['sources']['github:x/y']={'releases':[]}
        state,_=run(s)
        s['sources']['github:x/y']['releases'].append(item)
        state,report=run(s,state)
        self.assertEqual(report['stats']['new_events'],{'release':1})
        self.assertEqual(run(s,state)[1]['changes'],[])

    def test_hash_comparison_never_promotes_a_mirror(self):
        unfamiliar=model('other/chronos-2','d'*40)
        def family(*args):return dict(records=[*scan()['sources']['family:test']['records'],unfamiliar])
        with patch('discover_models.inspect_group',side_effect=family),patch(
                'discover_models.inspect_hashes',return_value={'hashes':['1'*64]}) as metadata:
            state,report=run(watch.collect(DATA,REFS,{},NOW))
            self.assertEqual(report['pending'][0]['comparison']['result'],'same weight hashes')
            self.assertEqual(report['pending'][0]['kind'],'verify publisher')
            self.assertEqual(metadata.call_count,2)
            second=watch.collect(DATA,REFS,state,NOW,wide=True)
            self.assertEqual(metadata.call_count,2)
            self.assertEqual(run(second,state)[1]['changes'],[])

    def test_partial_hashes_are_not_proof(self):
        row=dict(id='x/y',sha='a'*40,siblings=[dict(rfilename='a.bin',lfs={'sha256':'f'*64}),
                                               dict(rfilename='b.safetensors')])
        with patch('model_sources.fetch',return_value=(row,'')) as api:
            self.assertEqual(upstream.inspect_hashes('x/y','a'*40)['hashes'],[])
            self.assertIn('/api/models/x/y/revision/',api.call_args[0][0])
            self.assertRaises(ValueError,upstream.inspect_hashes,'x/y','b'*40)

    def test_read_only_metadata(self):
        for url in ('https://huggingface.co/amazon/test/resolve/main/model.safetensors',
                    'https://huggingface.co/api/models/amazon/test/resolve/main',
                    'https://github.com/a/b/archive/x.zip','http://huggingface.co/api/models',
                    'https://huggingface.co@bad.test/api/models'):
            self.assertRaises(ValueError,upstream.fetch,url)
        with patch('model_sources.fetch',return_value=([], '<https://example.com/next>; rel="next"')):
            self.assertRaises(ValueError,upstream.inspect_group,'amazon','chronos')
        self.assertRaises(ValueError,upstream.NoRedirect().redirect_request,'https://example.org')

    def test_duplicate_pins_and_review_required(self):
        self.assertRaises(ValueError,watch.references,DATA,[dict(repo='AMAZON/Chronos-2',revision='f'*40,reason='dup')])
        self.assertRaises(ValueError,watch.references,DATA,[dict(repo='x/y',revision='f'*40,reason=' ')])


    def test_shared_repository_requires_distinct_files_and_identical_revision(self):
        row=dict(type='model',repo='group/model',family='Test',revision='c'*40,checkpoint='first/model.bin')
        other=dict(row,checkpoint='second/model.bin')
        data=dict(DATA,resources=[row,other])
        self.assertEqual(list(watch.references(data,[])),['group/model'])
        for change in [dict(checkpoint=row['checkpoint']),dict(revision='d'*40),dict(family='Different'),
                       dict(checkpoint='../model.bin'),dict(checkpoint='/tmp/example'),dict(checkpoint='a//b'),
                       dict(checkpoint='')]:
            self.assertRaises(ValueError,watch.references,dict(DATA,resources=[row,dict(other,**change)]),[])
        self.assertRaises(ValueError,watch.references,data,[dict(other,reason='not a model')])

    def test_github_pinned_checkpoint_rechecked_without_a_release(self):
        sample=scan()
        item=dict(head_sha='c'*40,catalog_pin='c'*40,url='https://github.com/group/model/commit/'+'c'*40)
        sample['sources']['commit:group/model']=item
        state,report=run(sample)
        self.assertEqual(report['changes'],[])
        item.update(head_sha='d'*40,url='https://github.com/group/model/commit/'+'d'*40)
        state,report=run(sample,state)
        self.assertEqual(report['stats']['new_events'],{'code revision':1})
        self.assertEqual(report['changes'][0]['repo'],'group/model')
        self.assertEqual(run(sample,state)[1]['changes'],[])
        self.assertRaises(ValueError,upstream.inspect_github_tip,'bad/path/extra','c'*40)

    def test_weekly_rescan_and_fallback(self):
        def groups(owner,tag,since=None):
            if owner:raise ValueError('offline')
            return dict(records=[])
        with patch('discover_models.inspect_group',side_effect=groups),patch(
              'discover_models.inspect_pin',side_effect=lambda repo:dict(records=[model(repo,REFS[repo]['revision'])])):
            s=watch.collect(DATA,REFS,{},NOW)
            state,report=run(s)
            self.assertEqual(report['stats']['tag_scans'],len(watch.TAGS))
            self.assertEqual(report['stats']['verified'],len(REFS))
            self.assertEqual(len(s['errors']),len(watch.WATCH))
            for days,wide in [(1,False),(7,True)]:
                s=watch.collect(DATA,REFS,state,NOW+timedelta(days=days))
                self.assertEqual('tag:'+watch.TAGS[0] in s['sources'],wide)

if __name__=='__main__':
    unittest.main()
