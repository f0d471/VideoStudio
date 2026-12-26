from review import sections,qc,titles,out,json,wave,sp,check
meta=';FFMETADATA1\ntitle=第三轮专项研究\n';frames=0;chapters=[]
with wave.open(str(out/'Studio.wav'),'wb') as target:
 target.setparams((1,2,24000,0,'NONE',''))
 for k,title in titles.items():
  with wave.open(str(out/(k+'.wav')),'rb') as a:
   assert a.getnframes()==qc[k]['frames']*1000
   target.writeframes(a.readframes(a.getnframes()))
  for key,i,s,t,*_ in json.loads((out/(k+'.json')).read_text(encoding='utf8')):
   if not i and key in sections[k]:chapters.append((frames+t,title+' · '+sections[k][key]))
  frames+=qc[k]['frames']
for (start,title),(end,_) in zip(chapters,chapters[1:]+[(frames,'')]):
 meta+=f'[CHAPTER]\nTIMEBASE=1/24\nSTART={start}\nEND={end}\ntitle={title}\n'
(out/'chapters.txt').write_text(meta,encoding='utf8')
(out/'playlist.txt').write_text(''.join(f"file '{k}.mp4'\nduration {qc[k]['sec']:.9f}\n" for k in titles))
sp.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','playlist.txt','-i','Studio.wav','-i','chapters.txt','-map','0:v','-map','1:a','-map_chapters','2','-map_metadata','2','-c:v','copy','-c:a','aac','-b:a','160k','-movflags','+faststart','Studio.mp4'],cwd=out,check=True)
info=check('Studio')
assert info['frames']==frames
(out/'collection.json').write_text(json.dumps(dict(chapters=chapters,**info),ensure_ascii=False,indent=1))
