import unittest
import subprocess
import json
from tempfile import TemporaryDirectory
from pathlib import Path
from fixture import make
from rescue import digest, frames, compare


class TestRescue(unittest.TestCase):
    def test_pair(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            make(root)
            ref, phone = root/'ref.mp4', root/'phone.mp4'
            hashes = [digest(f) for f in [ref, phone]]
            cmd = ['python3','rescue.py', ref, phone, '--out', root]
            result = json.loads(subprocess.check_output(cmd))
            self.assertEqual(result['candidates'], [[3,6],[9,12]])
            self.assertEqual(compare(frames(ref),frames(ref))['candidates'], [])
            self.assertEqual(compare(frames(ref),frames(phone)[12:24])['status'],'review_pair')
            for i in [0,1]:
                save = cmd + ['--save', str(i)]
                subprocess.check_output(save)
                clip = root/f'memory-{i}.mp4'
                receipt = json.loads(clip.with_suffix('.json').read_text())
                self.assertEqual([receipt['reference_sha256'], receipt['source_sha256']],hashes)
                self.assertEqual(len(frames(clip)),12)
                before = digest(clip)
                retry = subprocess.run(save,capture_output=True)
                self.assertEqual(retry.returncode, 2)
                self.assertIn(b'Clip or receipt exists',retry.stderr)
                self.assertEqual(before,digest(clip))
            self.assertEqual(hashes,[digest(ref),digest(phone)])
