import ctypes as c, numpy as np,time,json,pathlib
lib=c.WinDLL("nvcuda")
def call(name,*args):
 err=getattr(lib,'cu'+name)(*args)
 if err:raise RuntimeError(name,err)
P=c.c_void_p
ptr=c.byref
call('Init',0)
ctx,m,f,a,b=[P() for _ in range(5)]
call('DevicePrimaryCtxRetain',ptr(ctx),0)
call('CtxSetCurrent',ctx)
call('ModuleLoadData',ptr(m),pathlib.Path('reduce.ptx').read_bytes())
call('ModuleGetFunction',ptr(f),m,b'sum32')
for v,size in [(a,128),(b,640)]:call('MemAlloc_v2',ptr(v),c.c_size_t(size))
args=(P*2)(c.addressof(a),c.addressof(b))
v=np.arange(1,33,dtype='uint32')
out=np.zeros((5,32),dtype='uint32')
call('MemcpyHtoD_v2',a,P(v.ctypes.data),c.c_size_t(128))
def run():
 call("LaunchKernel",f,1,1,1,32,1,1,0,None,args,None)
 call("CtxSynchronize")
run()
call('MemcpyDtoH_v2',P(out.ctypes.data),b,c.c_size_t(640))
times=[]
for i in range(101):
 t=time.perf_counter_ns();run();times.append(time.perf_counter_ns()-t)
for row,d in zip(out,[16,8,4,2,1]):
 v=v+v[np.where(np.arange(32)+d<32,np.arange(32)+d,np.arange(32))]
 assert (row==v).all()
print(json.dumps(dict(lanes=out.tolist(),host_ns=times)))
for x in a,b:call("MemFree_v2",x)
call("ModuleUnload",m)
call("DevicePrimaryCtxRelease_v2",0)
