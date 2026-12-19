"""Scaled CPU-only component faults. No acquisition, model, GPU, manager stop or cgroup writes."""
import ctypes as C,os,signal,time,struct,subprocess as sp,sys,json,hashlib
from pathlib import Path as P
assert __debug__ and os.environ['CUDA_VISIBLE_DEVICES']=='' and os.uname().machine=='x86_64'
lib=C.CDLL(None,use_errno=True)
def call(num,*args):
 r=lib.syscall(num,*args)
 if r<0:raise OSError(C.get_errno(),str(num))
 return r
def log(*a):print(time.monotonic(),*a,flush=True)
def run(*a):
 out=sp.check_output(a,text=True,timeout=4).strip()
 log(a,out)
 return out
assert len(list(P('/proc/self/task').iterdir()))==1
assert run('loginctl','show-user',str(os.getuid()),'-p','Linger')=='Linger=yes'
assert not any('nvidia' in str(p.readlink()) for p in P('/proc/self/fd').glob('*') if p.exists())
mask=2|4|8
fd=call(444,struct.pack('Q',mask),8,0)
for path in ('/usr','/proc','/sys','/etc','/run','/dev/null',os.getcwd()):
 h=os.open(path,os.O_PATH)
 call(445,fd,1,struct.pack('Qi',mask if path==os.getcwd() else 6 if path=='/dev/null' else 12,h),0)
 os.close(h)
assert lib.prctl(38,1,0,0,0)==0
call(446,fd,0)
os.close(fd)
try: open('/dev/zero','rb')
except PermissionError:log('denial ok')
else:raise RuntimeError('device access')
ctl=['systemctl','--user']
u='pbc-b4f-'+sys.argv[1]+'.scope'
assert not run(*ctl,'list-units','--all','--no-legend',u)
me=os.getpid()
ids={}
clock=time.monotonic
def until(t):
 while clock()<t:time.sleep(max(0,t-clock()))
def spawn():
 out=C.c_int(-1)
 args=(C.c_ulonglong*11)(4096,C.addressof(out),0,0,signal.SIGCHLD)
 pid=call(435,C.byref(args),C.sizeof(args))
 if pid==0:
  lib.prctl(1,9,0,0,0)
  if os.getppid()!=me:os._exit(3)
  os.closerange(0,65536)
  lib.sleep(24)
  os._exit(4)
 assert out.value>=0
 ids[pid]=out.value
 return pid
def describe():
 result={}
 for p in ids:
  stat=P('/proc/%s/stat'%p).read_text().split()
  assert int(stat[3])==me
  result[p]=[stat[21],hashlib.sha256(P('/proc/%s/exe'%p).read_bytes()).hexdigest()]
 return result
def reap():
 for p,fd in ids.items():
  _,s=os.waitpid(p,0)
  log('reaped',p,s)
  os.close(fd)
  assert s==15
 ids.clear()
# Watchdog path with manager absent, TERM-resistant direct child.
signal.signal(signal.SIGTERM,signal.SIG_IGN)
p=spawn()
signal.signal(signal.SIGTERM,signal.SIG_DFL)
log('watchdog',describe())
F=clock()+2
until(F)
a=clock()
signal.pidfd_send_signal(ids[p],15)
until(F+3)
b=clock()
signal.pidfd_send_signal(ids[p],9)
_,s=os.waitpid(p,0)
os.close(ids.pop(p))
log('watchdog dispatch and death',a-F,b-F,clock()-F,s)
assert s==9 and a-F<1 and b-F<4
# Independent manager expiry with no watchdog intervention. All stubs remain blocked.
for i in range(6):spawn()
identity=describe()
log('blocked',identity)
run('busctl','--user','call','org.freedesktop.systemd1','/org/freedesktop/systemd1','org.freedesktop.systemd1.Manager','StartTransientUnit','ssa(sv)a(sa(sv))',u,'fail','5','PIDs','au','6',*map(str,ids),'RuntimeMaxUSec','t','10000000','TimeoutStopUSec','t','3000000','KillMode','s','control-group','SendSIGKILL','b','true','0')
a=dict(x.split('=',1) for x in run(*ctl,'show',u,'-p','ActiveState,InvocationID,ControlGroup,ActiveEnterTimestampMonotonic,RuntimeMaxUSec,TimeoutStopUSec,KillMode,SendSIGKILL,Transient').splitlines())
assert all(a[k]==v for k,v in dict(ActiveState='active',Transient='yes',RuntimeMaxUSec='10s',TimeoutStopUSec='3s',KillMode='control-group',SendSIGKILL='yes').items())
root=P('/sys/fs/cgroup'+a['ControlGroup'])
assert root.name==u and int(a['InvocationID'],16)>0 and describe()==identity
assert set(map(int,(root/'cgroup.procs').read_text().split()))==set(ids)
F=int(a['ActiveEnterTimestampMonotonic'])/1e6+10
with open('identity','x') as f:
 json.dump([u,a,F,identity,P('/proc/sys/kernel/random/boot_id').read_text()],f)
 f.flush();os.fsync(f.fileno())
assert clock()<F-5
reap()
while root.exists() and clock()<F+5:time.sleep(.02)
log('empty',not root.exists(),clock()-F)
assert not root.exists() and -.1<clock()-F<5
log('CPU component PASS only')
