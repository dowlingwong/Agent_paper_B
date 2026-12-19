import os,sys,time,ctypes,subprocess as sp,stat,json
from pathlib import Path as P
def log(*a):print(time.monotonic(),*a,flush=True)
def require(x):
 if not x: raise RuntimeError('failed verification')
def read(p):return P(p).read_text().strip()
def write(p,x):
 log('write',p,x)
 P(p).write_text(str(x))
def wait(f,limit=5):
 end=time.monotonic()+limit
 while not f():
  if time.monotonic()>end:raise TimeoutError(str(f))
  time.sleep(.05)
def members(root):
 return {str(p.parent.relative_to(root)):sorted(map(int,read(p).split())) for p in root.rglob('cgroup.procs')}
def payload(u):
 require(os.environ['CUDA_VISIBLE_DEVICES']=='')
 root=P('/sys/fs/cgroup'+read('/proc/self/cgroup').split('::')[1])
 require(root.name==u)
 # Landlock ABI 1, allow file reads and writes only in this scope and private run directory.
 import struct
 libc=ctypes.CDLL(None,use_errno=True)
 def call(n,*a):
  r=libc.syscall(n,*a)
  if r<0:raise OSError(ctypes.get_errno(),str(n))
  return r
 mask=2|4|8|128|256
 fd=call(444,struct.pack('Q',mask),8,0)
 for path in (root,P.cwd()):
  h=os.open(path,os.O_PATH)
  call(445,fd,1,struct.pack('Qi',mask,h),0)
  os.close(h)
 require(libc.prctl(38,1,0,0,0)==0)
 call(446,fd,0)
 os.close(fd)
 try:open('/dev/null','rb')
 except PermissionError:log('device denial verified, CUDA empty')
 else:raise RuntimeError('device access')
 write('pid',os.getpid())
 wait(lambda:P('go').exists())
 driver=root/'driver'
 driver.mkdir()
 write(driver/'cgroup.procs',os.getpid())
 for g in (root,root/'workers'):
  if g!=root:g.mkdir()
  log(g,read(g/'cgroup.controllers'))
  write(g/'cgroup.subtree_control','+memory +pids')
  log('enabled',read(g/'cgroup.subtree_control'))
  if g!=root:
   for name,val in [('memory.max',134217728),('memory.swap.max',0)]:
    write(g/name,val)
    require(read(g/name)==str(val))
 expected={'.':[],'driver':[os.getpid()],'workers':[]}
 for rel in ['driver','workers/ar_worker','workers/ar_audit']:
  path=root/rel
  if rel!='driver':
   path.mkdir()
   write(path/'memory.max',67108864)
   write(path/'pids.max',4)
  pid=os.fork()
  if not pid:
   if rel!='driver':write(path/'cgroup.procs',os.getpid())
   time.sleep(45)
   os._exit(0)
  expected.setdefault(rel,[]).append(pid)
 expected['driver'].sort()
 wait(lambda:members(root)==expected)
 log('joined',expected)
 write('ready',json.dumps(expected))
 time.sleep(45)
def run(*a):
 log('query',a)
 out=sp.check_output(a,text=True,timeout=4).strip()
 log(out)
 return out
def persist(name,obj):
 with open(name,'x') as f:
  json.dump(obj,f);f.flush();os.fsync(f.fileno())
 h=os.open('.',os.O_DIRECTORY)
 os.fsync(h)
 os.close(h)
def phase(mode,u):
 os.mkdir(mode)
 os.chdir(mode)
 ctl=['systemctl','--user']
 require(run('loginctl','show-user',str(os.getuid()),'-p','Linger')=='Linger=yes')
 require(P('/sys/fs/cgroup/cgroup.controllers').exists())
 boot=read('/proc/sys/kernel/random/boot_id')
 def props():
  return dict(line.split('=',1) for line in run(*ctl,'show',u,'-p','Id,LoadState,ActiveState,Transient,Delegate,InvocationID,ControlGroup,ActiveEnterTimestampMonotonic,RuntimeMaxUSec,TimeoutStopUSec,KillMode,SendSIGKILL').splitlines())
 require(u not in run(*ctl,'list-units','--all','--no-legend',u))
 args=['systemd-run','--user','--scope','--unit='+u,'-p','Delegate=yes','-p','RuntimeMaxSec=20','-p','TimeoutStopSec=3s','-p','KillMode=control-group','-p','SendSIGKILL=yes',sys.executable,'-ISB','../probe.py',u]
 log('start',args)
 proc=sp.Popen(args)
 wait(lambda:(P('pid').exists() and read('pid')) or proc.poll()!=None)
 require(P('pid').exists())
 pid=int(read('pid'))
 a=props()
 require(all(a[k]==v for k,v in dict(Id=u,LoadState='loaded',ActiveState='active',Transient='yes',Delegate='yes',RuntimeMaxUSec='20s',TimeoutStopUSec='3s',KillMode='control-group',SendSIGKILL='yes').items()))
 require(len(a['InvocationID'])==32 and int(a['InvocationID'],16)>0)
 start=int(a['ActiveEnterTimestampMonotonic'])/1e6
 require(0<time.monotonic()-start<5)
 root=P('/sys/fs/cgroup'+a['ControlGroup'])
 require(root.name==u and members(root)=={'.':[pid]})
 def ticks():return read('/proc/%d/stat'%pid).split()[21]
 ident=dict(unit=u,boot=boot,properties=a,leader=pid,ticks=ticks(),key=P.cwd().parent.name,attempt=mode,gpu=None)
 ident.update(deadline=start+20,task='compute/20261219-76',leader_group=read('/proc/%d/cgroup'%pid))
 persist('identity',ident)
 log(ident)
 P('go').touch()
 wait(lambda:(P('ready').exists() and read('ready')) or proc.poll()!=None)
 expected=json.loads(read('ready'))
 def verify():
  require(json.loads(read('identity'))==ident and boot==read('/proc/sys/kernel/random/boot_id') and props()==a and ticks()==ident['ticks'])
  m=members(root)
  log('recursive membership',m)
  require(m==expected and sum(map(len,m.values()))==4)
 verify()
 children={p:(read('/proc/%d/stat'%p).split()[21],read('/proc/%d/cgroup'%p)) for group in expected.values() for p in group}
 log('children',children)
 persist('children',children)
 if mode=='expiry':
  wait(lambda:time.monotonic()>=start+18,21)
  verify()
  base=start+20
 else:
  verify()
  base=time.monotonic()
  require(base-start<10)
  run(*ctl,'stop',u)
 def empty():
  try:
   return 'populated 0' in read(root/'cgroup.events') and not any(members(root).values())
  except FileNotFoundError:
   return not root.exists()
 wait(empty,26)
 end=time.monotonic()
 log('empty',mode,'elapsed',end-start,'delta',end-base,'exists',root.exists(),'members',members(root),'return',proc.wait(timeout=4))
 require(-.2<end-base<5)
 os.chdir('..')
if sys.argv[1:]==['--fixture']:
 import tempfile
 with tempfile.TemporaryDirectory() as t:
  root=P(t)
  write(root/'cgroup.procs','')
  (root/'driver').mkdir()
  write(root/'driver/cgroup.procs','10\n11')
  require(members(root)=={'.':[],'driver':[10,11]})
  log('fixture pass')
elif len(sys.argv)==2:payload(sys.argv[1])
else:
 os.environ['CUDA_VISIBLE_DEVICES']=''
 require(len(sys.argv)==3 and sys.argv[1]!=sys.argv[2])
 for mode,u in zip(('expiry','explicit'),sys.argv[1:]):
  try:phase(mode,u)
  except Exception:
   log('STOP',mode,u)
   sp.run(['systemctl','--user','show',u,'-p','LoadState,ActiveState,InvocationID,ControlGroup,Result'],timeout=4)
   raise
 log('PASS')
