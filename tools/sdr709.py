"""Opt-in H.264 SDR delivery for a composed RGB frame."""
import json
import subprocess
import sys

EXPECTED = dict(codec_name="h264", pix_fmt="yuv420p", color_range="tv",
                color_space="bt709", color_transfer="bt709", color_primaries="bt709")


def output_args(filters):
    p = EXPECTED
    convert = f"format=gbrp,scale=out_color_matrix={p['color_space']}:out_range={p['color_range']},format={p['pix_fmt']}"
    return ["-vf", ",".join(filter(None, [filters, convert])),
            "-colorspace", p["color_space"], "-color_primaries", p["color_primaries"],
            "-color_trc", p["color_transfer"], "-color_range", p["color_range"]]


def validate(stream):
    actual = {key: stream.get(key) for key in EXPECTED}
    errors = [f"{k}={actual[k]} (expected {v})" for k, v in EXPECTED.items() if actual[k] != v]
    if errors:
        raise ValueError("SDR-001: " + ", ".join(errors) +
                         ". Check delivery target and use sdr709.output_args for SDR-001.")
    return actual


def probe(path):
    meta = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0",
                                    "-show_streams", "-of", "json", path])
    streams = json.loads(meta)["streams"]
    if not streams:
        raise ValueError("SDR-001: missing video stream")
    return validate(streams[0])


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python tools/sdr709.py FILE")
    try:
        print(json.dumps(probe(sys.argv[1])))
    except ValueError as error:
        sys.exit(str(error))
