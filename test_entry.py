"""Gate tests: grader-style run, determinism, size, pure stdlib."""
import os
import struct
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))


def run(out):
    env = dict(os.environ, MAKEFUN_OUTPUT_DIR=out)
    subprocess.run([sys.executable, "-P", "-s",
                    os.path.join(HERE, "main.py")],
                   cwd="/", env=env, check=True, timeout=60)
    with open(os.path.join(out, "entry.png"), "rb") as f:
        return f.read()


class Gate(unittest.TestCase):
    def test_gate_and_determinism(self):
        with tempfile.TemporaryDirectory() as a, \
                tempfile.TemporaryDirectory() as b:
            one, two = run(a), run(b)
        self.assertEqual(one, two)
        self.assertEqual(one[:8], b"\x89PNG\r\n\x1a\n")
        self.assertEqual(struct.unpack(">II", one[16:24]), (1024, 1024))
        self.assertLessEqual(len(one), 1048576)

    def test_no_third_party_imports(self):
        src = open(os.path.join(HERE, "main.py")).read()
        for bad in ("PIL", "numpy", "cv2", "requests"):
            self.assertNotIn("import " + bad, src)


if __name__ == "__main__":
    unittest.main()
