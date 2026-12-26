import subprocess
import tempfile
import unittest
from pathlib import Path

import sdr709


class DeliveryTests(unittest.TestCase):
    def test_old_delivery(self):
        old = dict(codec_name="h264", pix_fmt="gbrp", color_range="pc", color_space="gbr")
        with self.assertRaisesRegex(ValueError, "SDR-001: pix_fmt=gbrp"):
            sdr709.validate(old)

    def test_missing_metadata(self):
        for key in sdr709.EXPECTED:
            stream = sdr709.EXPECTED.copy()
            del stream[key]
            with self.assertRaisesRegex(ValueError, key):
                sdr709.validate(stream)

    def test_actual_export(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sample.mp4"
            subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-f", "lavfi", "-i",
                            "testsrc=size=320x180:rate=24:duration=0.5",
                            *sdr709.output_args("setpts=PTS-STARTPTS"),
                            "-c:v", "libx264", str(path)], check=True)
            self.assertEqual(sdr709.probe(path), dict(codec_name="h264", pix_fmt="yuv420p",
                color_range="tv", color_space="bt709", color_transfer="bt709", color_primaries="bt709"))


if __name__ == "__main__":
    unittest.main()
