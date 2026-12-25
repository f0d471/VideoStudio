$ErrorActionPreference='Stop'
Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
using System.Diagnostics;
public static class MatrixLab {
 const string dll="nvcuda.dll";
 [DllImport(dll)] static extern int cuInit(int flags);
 [DllImport(dll)] static extern int cuDevicePrimaryCtxRetain(out IntPtr context,int device);
 [DllImport(dll)] static extern int cuDevicePrimaryCtxRelease_v2(int device);
 [DllImport(dll)] static extern int cuCtxSetCurrent(IntPtr context);
 [DllImport(dll)] static extern int cuModuleLoadData(out IntPtr module,string ptx);
 [DllImport(dll)] static extern int cuModuleUnload(IntPtr module);
 [DllImport(dll)] static extern int cuModuleGetFunction(out IntPtr fun,IntPtr module,string name);
 [DllImport(dll)] static extern int cuMemAlloc_v2(out long p,long bytes);
 [DllImport(dll)] static extern int cuMemFree_v2(long p);
 [DllImport(dll)] static extern int cuMemcpyHtoD_v2(long p,float[] data,long bytes);
 [DllImport(dll)] static extern int cuMemcpyDtoH_v2([Out] float[] data,long p,long bytes);
 [DllImport(dll)] static extern int cuCtxSynchronize();
 [DllImport(dll)] static extern int cuLaunchKernel(IntPtr f,int x,int y,int z,int bx,int by,int bz,int shared,IntPtr stream,IntPtr[] args,IntPtr extra);
 static void Check(int code){if(code!=0)throw new Exception("CUDA "+code);}
 static string Source(int n,bool trans){
 return @".version 7.8
.target sm_89
.address_size 64
.visible .entry dot(.param .u64 A,.param .u64 B,.param .u64 C){
 .reg .b32 r<12>;
 .reg .b64 p<10>;
 .reg .f32 f<3>;
 .reg .pred done;
 ld.param.u64 p0,[A];
 ld.param.u64 p1,[B];
 ld.param.u64 p2,[C];
 mov.u32 r0,%ctaid.x;
 mov.u32 r1,%tid.x;
 mad.lo.u32 r2,r0,32,r1;
 mov.u32 r0,%ctaid.y;
 mov.u32 r1,%tid.y;
 mad.lo.u32 r3,r0,4,r1;
 mul.lo.u32 r4,r3,N_;
 add.u32 r5,r4,r2;
 mul.wide.u32 p3,r5,4;
 add.u64 p2,p2,p3;
 mul.wide.u32 p4,r4,4;
 add.u64 p0,p0,p4;
 mul.wide.u32 p5,r2,BSTART;
 add.u64 p1,p1,p5;
 mov.f32 f0,0f00000000;
 mov.u32 r6,0;
 LOOP:
 ld.global.f32 f1,[p0];
 ld.global.f32 f2,[p1];
 fma.rn.f32 f0,f1,f2,f0;
 add.u64 p0,p0,4;
 add.u64 p1,p1,BSTEP;
 add.u32 r6,r6,1;
 setp.lt.u32 done,r6,N_;
 @done bra LOOP;
 st.global.f32 [p2],f0;
 ret;
}".Replace("N_",n.ToString()).Replace("BSTART",(trans?4*n:4).ToString()).Replace("BSTEP",(trans?4:4*n).ToString());
 }
 static void Run(int n){
 int count=n*n;long bytes=count*4;
 float[] a=new float[count],b=new float[count],bt=new float[count],answer=new float[count],output=new float[count];
 Random rnd=new Random(2026);
 for(int i=0;i<count;i++){a[i]=rnd.Next(-4,5);b[i]=rnd.Next(-4,5);bt[i%n*n+i/n]=b[i];}
 for(int i=0;i<n;i++)for(int j=0;j<n;j++)for(int k=0;k<n;k++)answer[i*n+j]+=a[i*n+k]*bt[j*n+k];
 IntPtr[] args=new IntPtr[3],fn=new IntPtr[2],mods=new IntPtr[2];
 long[] ptr=new long[3];
 try{
 for(int i=0;i<3;i++){Check(cuMemAlloc_v2(out ptr[i],bytes));args[i]=Marshal.AllocHGlobal(8);Marshal.WriteInt64(args[i],ptr[i]);}
 Check(cuMemcpyHtoD_v2(ptr[0],a,bytes));
 for(int i=0;i<2;i++){Check(cuModuleLoadData(out mods[i],Source(n,i==1)));Check(cuModuleGetFunction(out fn[i],mods[i],"dot"));}
 for(int r=0;r<7;r++)for(int q=0;q<2;q++){
 int m=(r+q)%2;
 Check(cuMemcpyHtoD_v2(ptr[1],m==0?b:bt,bytes));
 Array.Fill(output,float.NaN);Check(cuMemcpyHtoD_v2(ptr[2],output,bytes));
 Action launch=()=>Check(cuLaunchKernel(fn[m],n/32,n/4,1,32,4,1,0,IntPtr.Zero,args,IntPtr.Zero));
 launch();Check(cuCtxSynchronize());
 var watch=Stopwatch.StartNew();for(int rep=0;rep<16;rep++)launch();Check(cuCtxSynchronize());watch.Stop();
 Check(cuMemcpyDtoH_v2(output,ptr[2],bytes));
 for(int i=0;i<count;i++)if(answer[i]!=output[i])throw new Exception("Mismatch "+i);
 Console.WriteLine("{0},{1},{2},{3:F6},{4},{5}",n,m==0?"B":"BT",r,watch.Elapsed.TotalMilliseconds/16,count,output[0]);
 }
 }finally{
 foreach(var p in args)Marshal.FreeHGlobal(p);
 foreach(var p in ptr)if(p!=0)Check(cuMemFree_v2(p));
 foreach(var module in mods)if(module!=IntPtr.Zero)Check(cuModuleUnload(module));
 }
 }
 public static void MainRun(){
 Check(cuInit(0));Check(cuDevicePrimaryCtxRetain(out var ctx,0));
 try{Check(cuCtxSetCurrent(ctx));Console.WriteLine("N,layout,round,ms,checked,C00");Run(128);Run(256);Run(512);}
 finally{cuCtxSetCurrent(IntPtr.Zero);cuDevicePrimaryCtxRelease_v2(0);}
 }
}
'@
[MatrixLab]::MainRun()
