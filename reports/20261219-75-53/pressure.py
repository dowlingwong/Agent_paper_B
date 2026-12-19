"""Mac CPU development surrogate only. No process control or GPU access."""
import sys,subprocess as sp,os,json,tempfile,time
from pathlib import Path
assert __debug__
now=time.monotonic_ns
def wait(t):
    while (d:=t-now())>0: time.sleep(d/1e9)
def child(role,file):
    p=Path(file)
    if role=='controller':
        return
    if role=='output':
        while True:
            try:os.write(1,b'x'*16384)
            except BrokenPipeError:return
    while not p.exists():time.sleep(.001)
    F=json.loads(p.read_bytes())['F']
    if role=='load':
        while now()<F+60000000:pass
    elif role=='callback':
        time.sleep(.28)
    elif role=='observer':
        print(F,now())
    else:
        wait(F)
        term=now()
        target=(term if role=='scope' else F)+30000000
        wait(target)
        print(term,target,now())
if len(sys.argv)>1:
    child(*sys.argv[1:])
    sys.exit(0)
for T in (95,5615):
    for path in ('scope','watchdog'):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'intent'
            def spawn(role):return sp.Popen([sys.executable,'-B',__file__,role,str(p)],stdout=sp.PIPE)
            timer,load,callback,output=[spawn(k) for k in (path,'load','callback','output')]
            assert spawn('controller').wait()==0
            # Verify output producer has filled the pipe without draining it.
            import select
            assert select.select([output.stdout],[],[],1)[0]
            F=now()+160000000
            t0=F-(T+4)*10000000
            with open(str(p)+'.tmp','x') as f:
                json.dump(dict(t0=t0,T=T,F=F),f)
                f.flush()
                os.fsync(f.fileno())
            os.replace(str(p)+'.tmp',p)
            wait(F-20000000)
            obs=spawn('observer')
            term,target,kill=map(int,timer.communicate(timeout=3)[0].split())
            blocked=callback.poll() is None and output.poll() is None
            output.stdout.close()
            saved,reload_time=map(int,obs.communicate(timeout=3)[0].split())
            assert saved==F and blocked and all(x.wait(timeout=3)==0 for x in (load,output,callback,timer,obs))
            assert term>=F and kill>=target
            print(json.dumps(dict(path=path,T=T,t0=t0,F=F,observer=reload_time,term=term,target=target,kill=kill,dispatch_ns=term-F,escalate_ns=kill-target,blocked=blocked)))
