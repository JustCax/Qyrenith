#!/usr/bin/env python3
"""Offline reproducible benchmark for Qyrenith v1.1.0. Linux, no CI."""
import argparse, hashlib, json, os, statistics, subprocess, sys, tempfile, time
from pathlib import Path
EXPECTED={'qyrenith.py':'7e592ed54f6b9ee6b000339ccbc664329a1995ba','qyrenith_engine/__init__.py':'cbaaa6819bf21afc56db1df94d4abdbf30f1a2e6','qyrenith_engine/analysis.py':'e73f28f7f54bc90ea5053f3c5941f1048e6e6fec','qyrenith_engine/boundary.py':'49367314b2ac1f205871afe425fba3a280de31e4','qyrenith_engine/execution.py':'7b28a860ae9363e36de5c65d48dbb7994ec1c7bc'}
def blob(p):
    b=p.read_bytes();return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def dump(p,data):p.write_text(json.dumps(data,indent=2,sort_keys=True)+'\n')
def main():
    p=argparse.ArgumentParser();p.add_argument('--source',required=True,type=Path);p.add_argument('--output',required=True,type=Path);a=p.parse_args()
    src=a.source.resolve();out=a.output.resolve();logs=out/'logs';logs.mkdir(parents=True,exist_ok=True)
    observed={k:blob(src/k) for k in EXPECTED};assert observed==EXPECTED, 'Release runtime mismatch'
    dump(out/'runtime-verification.json',{'tag':'v1.1.0','commit':'1bb94e4f12e01a13a83b446c7cb7a480613dd7fa','expected':EXPECTED,'observed':observed})
    env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',PYTHONHASHSEED='0');sys.dont_write_bytecode=True;sys.path.insert(0,str(src))
    from qyrenith_engine import analyze_project, build_change_impact, compare_baselines, inspect_project_boundary, run_bounded_process
    performance=[];checks=[]
    def run(name,cmd,verify,n=None):
        rows=[]
        for i in range(3):
            base=logs/f'{name}-{i+1}';m=base.with_suffix('.time.txt');j=base.with_suffix('.json');e=base.with_suffix('.stderr.txt')
            t=time.perf_counter()
            with j.open('wb') as stdout,e.open('wb') as stderr:
                r=subprocess.run(['/usr/bin/time','-f','%M %U %S','-o',str(m),sys.executable,str(src/'qyrenith.py'),*map(str,cmd)],cwd=src,env=env,stdout=stdout,stderr=stderr,timeout=60)
            elapsed=time.perf_counter()-t;met=m.read_text().splitlines()[-1].split();d=json.loads(j.read_text())
            rows.append({'wall_seconds':elapsed,'peak_rss_kib':int(met[0]),'user_seconds':float(met[1]),'system_seconds':float(met[2]),'exit_code':r.returncode,'assertions_passed':r.returncode==0 and bool(verify(d)),'log':j.name})
        row={'name':name,'file_count':n,'command':list(map(str,cmd)),'runs':rows,'median_wall_seconds':statistics.median(r['wall_seconds'] for r in rows),'median_peak_rss_mib':statistics.median(r['peak_rss_kib'] for r in rows)/1024,'all_pass':all(r['assertions_passed'] for r in rows)};performance.append(row);dump(out/'performance.json',performance);print(name,round(row['median_wall_seconds'],4),round(row['median_peak_rss_mib'],2),row['all_pass'],flush=True)
    def check(name,expected,actual):
        checks.append({'name':name,'expected':expected,'observed':actual,'pass':expected==actual});dump(out/'correctness.json',checks);print(name,expected==actual,flush=True)
    run('builtin',['benchmark','--project',src],lambda r:len(r['results'])==11 and all(x['status']=='PASS' for x in r['results']))
    with tempfile.TemporaryDirectory(prefix='qyrenith-benchmark-') as tmp:
        root=Path(tmp)
        for n in (100,1000,10000):
            d=root/f'project-{n}';d.mkdir()
            for i in range(n):
                pre=f'import m{i-1:05d}\n' if i else '';(d/f'm{i:05d}.py').write_text(pre+f'def f{i:05d}(x):\n    return x + {i}\n')
            run(f'source-{n}',['source-analysis','--project',d],lambda r:r['status']=='PASS' and r['files_analyzed']==n and r['execution_performed'] is False,n)
            run(f'impact-{n}',['impact','--project',d,'m00000.py'],lambda r:r['status']=='PASS' and r['affected']==[f'm{i:05d}.py' for i in range(1,n)] and r['direct_dependents']==['m00001.py'],n)
            run(f'boundary-{n}',['boundary-check','--project',d],lambda r:r['status']=='PASS' and r['inspected_entries']==n,n)
        mixed=root/'mixed';mixed.mkdir()
        for i in range(50):
            (mixed/f'good_{i:02}.py').write_text(f'def good(x):\n    return x + {i}\n');(mixed/f'bad_{i:02}.py').write_text(['def broken(:\n','if True\n    pass\n','value = (\n','return 1\n    bad_indent\n','class Broken(\n'][i%5])
        r=analyze_project(mixed);dump(logs/'mixed-source-analysis.json',r);pred={x['path']:x['syntax'] for x in r['files']};truth={f'{kind}_{i:02}.py':status for i in range(50) for kind,status in [('good','PASS'),('bad','FAIL')]}
        check('syntax-classification-100',{'TP':50,'TN':50,'FP':0,'FN':0,'status':'FAIL'},{'TP':sum(pred.get(p)=='FAIL' for p,v in truth.items() if v=='FAIL'),'TN':sum(pred.get(p)=='PASS' for p,v in truth.items() if v=='PASS'),'FP':sum(pred.get(p)=='FAIL' for p,v in truth.items() if v=='PASS'),'FN':sum(pred.get(p)!='FAIL' for p,v in truth.items() if v=='FAIL'),'status':r['status']})
        d=root/'clean';d.mkdir();(d/'a.py').write_text('x=1\n');(d/'b.py').write_text('import a\n');(d/'c.py').write_text('import b\n')
        before=analyze_project(d);check('clean-source','PASS',before['status']);check('transitive-impact',['b.py','c.py'],build_change_impact(d,['a.py'])['affected']);check('missing-changed-file','UNKNOWN',build_change_impact(d,['missing.py'])['status']);check('parent-traversal-input','UNKNOWN',build_change_impact(d,['../a.py'])['status']);check('source-file-limit','BLOCKED',analyze_project(d,max_files=2)['status']);check('boundary-entry-limit','BLOCKED',inspect_project_boundary(d,max_entries=2)['status']);(d/'a.py').write_text('def broken(:\n');check('baseline-syntax-regression',['a.py'],compare_baselines(before,analyze_project(d))['syntax_regressions'])
        empty=root/'empty';empty.mkdir();check('empty-inventory','UNKNOWN',analyze_project(empty)['status']);outside=root/'outside.py';outside.write_text('x=1\n');(empty/'escape.py').symlink_to(outside);b=inspect_project_boundary(empty);dump(logs/'boundary-escape.json',b);check('external-symlink',['REVIEW_REQUIRED','FS001'],[b['status'],b['findings'][0]['code']]);check('source-symlink','BLOCKED',analyze_project(empty)['status'])
        pure=root/'no-execute';pure.mkdir();(pure/'side_effect.py').write_text('from pathlib import Path\nPath(__file__).with_suffix(".marker").write_text("executed")\n');r=analyze_project(pure);check('static-analysis-does-not-execute',['PASS',False,False],[r['status'],r['execution_performed'],(pure/'side_effect.marker').exists()])
        for name,code,kwargs,expected in [('bounded-success','print("ok")',{},'PASS'),('bounded-nonzero','raise SystemExit(3)',{},'FAIL'),('bounded-timeout','import time; time.sleep(3)',{'timeout':1},'BLOCKED'),('bounded-output-limit','print("x" * 100000)',{'output_limit':256},'BLOCKED'),('bounded-stdin-closed','import sys; assert sys.stdin.read() == ""',{},'PASS')]:
            r=run_bounded_process([sys.executable,'-c',code],pure,**kwargs);dump(logs/f'{name}.json',r);check(name,expected,r['status'])
        try:run_bounded_process([sys.executable,'-c','pass'],pure,env_overrides={'BENCHMARK_UNAPPROVED':'x'});s='ACCEPTED'
        except ValueError:s='REJECTED'
        check('environment-allowlist','REJECTED',s)
    print('Independent assertions:',sum(r['pass'] for r in checks),'/',len(checks),flush=True)
    return 0 if all(r['pass'] for r in checks) and all(r['all_pass'] for r in performance) else 1
if __name__=='__main__':sys.exit(main())
