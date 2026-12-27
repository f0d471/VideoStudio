"""Check final decoded frames against selected facts, in addition to deliver.py."""
import json
from pathlib import Path
import subprocess
import numpy as np
from film import OUT, load_timeline
from scenes import draw_frame

def decoded(frame):
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-ss", f"{frame / 24:.7f}", "-i", str(OUT / "EP02-review.mp4"),
        "-frames:v", "1", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"
    ])
    return np.frombuffer(raw, np.uint8).reshape(1080,1920,3).astype(float)

def check():
    timeline=load_timeline()
    errors={}
    for key,idx in [
        ("bits",4),("list",2),("inverse",5),("dirs_code",4),("dirs_code",8),
        ("shader",4),("shader",7),("combine",9),("reconstruct",2),
        ("reverse",7),("corner",10),("cavity",5),("law",9),
        ("shadow_end",0),("shadow_end",1)
    ]:
        _,_,sentence,b,l,n,h=next(c for c in timeline if c[:2]==[key,idx])
        f=round(n*.82)
        actual=decoded(b+l+f)
        expected=np.asarray(draw_frame(key,idx,f/n,sentence),dtype=float)
        # BT.709 chroma subsampling/codec introduce small edge differences.
        error=float(np.abs(actual-expected).mean())
        errors[f"{key}.{idx}"]=[b+l+f,round(error,3)]
        assert error < 7, (key,idx,error)
        if key=="reconstruct":
            # Visible blue floor inside the leader circle, not the cream top.
            rgb=actual[410:504,608:702].mean(axis=(0,1))
            assert rgb[2] > rgb[0]+45, rgb
        if key=="shadow_end":
            if idx==0:
                old=actual
            else:
                # Fixed camera. Compare stone patch below the tower, away from captions.
                change=(actual-old)[725:903,815:1075].mean(axis=2)
                lit=int(np.sum(change>55))
                assert lit>2500,lit
    result={"frame_and_mean_absolute_rgb_error":errors,
            "floor_mean_rgb":rgb.round(2).tolist(),"brighter_pixels_in_shadow_crop":lit}
    (OUT/"shots.json").write_text(json.dumps(result,indent=2),encoding="utf8")
    print(result)

if __name__=="__main__":
    check()
