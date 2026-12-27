"""Generate local HTML review player with chapter & sentence seek for EP02."""
import html
import json
import subprocess as sp
from pathlib import Path

from deliver import CHAPTERS, OUT

HERE = Path(__file__).resolve().parent


def fmt(f):
    return "%02d:%02d" % (f // 1440, (f // 24) % 60)


def button(f, s):
    return f'<button data-start="{f/24:.6f}"><time>{fmt(f)}</time><span>{html.escape(s)}</span></button>'


if __name__ == "__main__":
    cues = json.loads((HERE / "timeline.json").read_text(encoding="utf8"))
    nav = ""
    lines = ""
    scene_start = {}
    for k, i, s, b, l, n, h in cues:
        if i == 0:
            scene_start[k] = b
            if k in CHAPTERS:
                nav += button(b, CHAPTERS[k])
        lines += button(b + l - 2, s)

    page = f"""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>体素与表面 · EP02</title><style>
*{{box-sizing:border-box}}body{{margin:0;background:#10232c;color:#f6f4ea;font:16px "Microsoft Yahei",sans-serif}}
main{{padding:3vw;max-width:2080px;margin:auto}}h1{{font-size:clamp(22px,2vw,44px);letter-spacing:.04em;margin:0 0 2vw}}small{{font:600 15px monospace;color:#8cdbc6;display:block;margin-bottom:8px}}
article{{display:grid;grid-template-columns:minmax(0,1fr) minmax(315px,24%);gap:2vw}}video{{width:100%;background:#07151d}}
button{{font:inherit;border:0;display:flex;align-items:baseline;text-align:left;padding:11px 8px;color:#cee0e6;background:none;cursor:pointer;line-height:1.65;border-radius:5px}}time{{font:14px monospace;color:#8cdbc6;margin-right:15px}}button:hover,.on{{background:#24424c;color:white}}nav{{display:flex;border-bottom:1px solid #36525d;margin-bottom:10px}}nav .on{{color:#ffce72}}section{{overflow:auto;max-height:42vw;scrollbar-color:#46717c transparent}}section button{{width:100%}}a{{color:#94e3d2;text-decoration:none;margin-right:2em;display:inline-block;padding:18px 0}}
@media(max-width:950px){{article{{display:block}}section{{max-height:50vh}}}}</style>
<main><small>GPU 体系结构　/　02</small><h1>体素与表面</h1><article><div><video src="EP02-review.mp4" controls playsinline preload="metadata" poster="海岛坑口.jpg"></video><a href="EP02-review.mp4">打开原片</a><a href="EP02.srt">字幕文件</a></div>
<aside><nav><button class="on">章节</button><button>旁白</button></nav><section>{nav}</section><section hidden>{lines}</section></aside></article></main>
<script>
const v=document.querySelector('video'),lists=[...document.querySelectorAll('section')],tabs=[...document.querySelectorAll('nav button')];
tabs.forEach((b,i)=>b.onclick=()=>{{lists.forEach((l,j)=>{{l.hidden=i!==j;tabs[j].classList.toggle('on',i===j)}});lists[i].querySelector('.on')?.scrollIntoView({{block:'nearest'}})}});
for(const l of lists){{const buttons=[...l.children];for(const b of buttons)b.onclick=()=>{{v.currentTime=Number(b.dataset.start);v.play()}};
v.addEventListener('timeupdate',()=>{{const b=buttons.filter(x=>Number(x.dataset.start)<=v.currentTime+.001).at(-1);if(b&&!b.classList.contains('on')){{l.querySelector('.on')?.classList.remove('on');b.classList.add('on');if(!l.hidden&&!l.matches(':hover'))l.scrollTop=b.offsetTop-l.offsetTop-l.clientHeight*.32}}}})}}
</script></html>"""
    (OUT / "index.html").write_text(page, encoding="utf8")

    # Export key full-res stills directly from final EP02-review.mp4
    picks = [
        ("pit", "海岛坑口.jpg", 2),
        ("stride", "三轴跨步.jpg", 4),
        ("inverse", "编号反推.jpg", 5),
        ("dirs_code", "方向与代码.jpg", 4),
        ("bits", "六位开关.jpg", 4),
        ("combine", "重复标记.jpg", 9),
        ("shader", "着色器.jpg", 4),
        ("reconstruct", "坑底.jpg", 2),
        ("delta58", "逐面变化.jpg", 8),
        ("reverse", "更新范围.jpg", 7),
        ("candidates", "候选与幽灵顶盖.jpg", 6),
        ("corner", "角块迁移.jpg", 8),
        ("cavity", "封闭空腔.jpg", 5),
        ("law", "面数通式.jpg", 4),
        ("shadow_end", "阴影.jpg", 2),
    ]
    for key, fname, idx in picks:
        _,_,_,base,lead,n,_=next(c for c in cues if c[:2]==[key,idx])
        sec=(base+lead+round(.82*n))/24
        sp.run(
            ["ffmpeg", "-v", "error", "-y", "-ss", f"{sec:.2f}", "-i", str(OUT / "EP02-review.mp4"), "-frames:v", "1", "-q:v", "2", str(OUT / fname)],
            check=True,
        )
    from PIL import Image
    sheet=Image.new('RGB',(1440,1350))
    for j,(_,name,_) in enumerate(picks):
        with Image.open(OUT/name) as im:
            sheet.paste(im.resize((480,270),Image.Resampling.LANCZOS),(480*(j%3),270*(j//3)))
    sheet.save(OUT/'sample.jpg',quality=94)
    print(f"Player & keyframes written to {OUT}")
