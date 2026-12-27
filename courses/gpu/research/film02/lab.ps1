param([string]$OutputDirectory="$PSScriptRoot/../../../../out/gpu/research/round2/repeat")
$ErrorActionPreference='Stop'
# Share the driver bindings and baseline without executing the original benchmark.
$raw=Get-Content "$PSScriptRoot/../gemm.ps1" -Raw
$code=$raw.Substring($raw.IndexOf('using System;'))
$code=$code.Substring(0,$code.IndexOf(' static void Run('))
$run=$raw.Substring($raw.IndexOf(' static void Run('))
$run=$run.Substring(0,$run.IndexOf(' public static void MainRun'))
$run=$run.Replace('IntPtr[2]','IntPtr[3]').Replace('i<2','i<3').Replace('Source(n,i==1)','i==2?Four(n):Source(n,i==1)').Replace('q<2','q<3').Replace('r<7','r<9').Replace('(r+q)%2','(r+q)%3').Replace('m==0?b:bt','m==1?bt:b').Replace('n/4,1','n/(m==2?16:4),1').Replace('m==0?"B":"BT"','m==0?"B":m==1?"BT":"R4"')
$extra=@'
 static string Four(int n){
 string s=Source(n,false).Replace("f<3>","f<6>").Replace("r0,4,r1","r0,4,r1;\n shl.b32 r3,r3,2");
 string init="",ops="",stores="";
 for(int i=1;i<4;i++){
 int off=i*n*4; string reg="f"+(2+i);
 init+="mov.f32 "+reg+",0f00000000;\n";
 ops+=$"ld.global.f32 f1,[p0+{off}]; fma.rn.f32 {reg},f1,f2,{reg};\n";
 stores+=$"st.global.f32 [p2+{off}],{reg};\n";
 }
 return s.Replace("LOOP:",init+"LOOP:").Replace("add.u64 p0,p0,4;",ops+"add.u64 p0,p0,4;").Replace("ret;",stores+"ret;");
 }
 static void Eaves(){
 // M times six roof vertices. One active thread per output element.
 float[] a={2,3,0,1},b={4,-3,-3,4,-1,2,5,5,0,0,2.5f,2.5f},c=new float[12];
 string s=Source(6,false).Replace("done,r6,6","done,r6,2").Replace("r4,r3,6","r4,r3,2").Replace("r5,r4,r2","r5,r4,r4; add.u32 r5,r5,r4; add.u32 r5,r5,r2");
 // use 6 x 2 threads in one block
 System.IO.File.WriteAllText("roof.ptx",s);
 Check(cuModuleLoadData(out var mod,s));Check(cuModuleGetFunction(out var f,mod,"dot"));
 var args=new IntPtr[3];var p=new long[3];
 for(int i=0;i<3;i++){Check(cuMemAlloc_v2(out p[i],48));args[i]=Marshal.AllocHGlobal(8);Marshal.WriteInt64(args[i],p[i]);}
 Check(cuMemcpyHtoD_v2(p[0],a,16));Check(cuMemcpyHtoD_v2(p[1],b,48));
 Check(cuLaunchKernel(f,1,1,1,6,2,1,0,IntPtr.Zero,args,IntPtr.Zero));
 Check(cuMemcpyDtoH_v2(c,p[2],48));
 string log="x,y,u,v\n";
 for(int j=0;j<6;j++){if(c[j]!=2*b[j]+3*b[j+6]||c[j+6]!=b[j+6])throw new Exception("roof");log+=$"{b[j]},{b[j+6]},{c[j]},{c[j+6]}\n";}
 System.IO.File.WriteAllText("roof.csv",log);
 foreach(var x in p)Check(cuMemFree_v2(x));foreach(var x in args)Marshal.FreeHGlobal(x);Check(cuModuleUnload(mod));
 }
 public static void Test(){
 System.Globalization.CultureInfo.CurrentCulture=System.Globalization.CultureInfo.InvariantCulture;
 Check(cuInit(0));Check(cuDevicePrimaryCtxRetain(out var ctx,0));Check(cuCtxSetCurrent(ctx));
 try{Eaves();System.IO.File.WriteAllText("four.ptx",Four(512));Console.WriteLine("N,layout,round,ms,checked,C00");Run(128);Run(256);Run(512);}
 finally{cuCtxSetCurrent(IntPtr.Zero);cuDevicePrimaryCtxRelease_v2(0);}
 }
}
'@
if(!(Test-Path -LiteralPath $OutputDirectory)){New-Item -ItemType Directory -Path $OutputDirectory | Out-Null}
$old=[Environment]::CurrentDirectory
try{
 [Environment]::CurrentDirectory=(Resolve-Path $OutputDirectory).Path
 Add-Type -TypeDefinition ($code+$run+$extra)
 [MatrixLab]::Test()
}finally{[Environment]::CurrentDirectory=$old}
