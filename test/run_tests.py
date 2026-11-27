"""Run from repo root: python test/run_tests.py"""
import os, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAIN = os.path.join("src", "main.py")
# (source, expected file, expect success?)
CASES = [
    ("test/dev1_guide_example.asm", "test/dev1_guide_example.expected.obj", True),
    ("test/dev2_indexed_clear.asm", "test/dev2_indexed_clear.expected.obj", True),
    ("test/dev3_text_split.asm", "test/dev3_text_split.expected.obj", True),
    ("test/dev4_odd_hex.asm", "test/dev4_odd_hex.expected.txt", False),
    ("test/dev5_start_label_res0.asm", "test/dev5_start_label_res0.expected.obj", True),
    ("test/dev6_negative_res.asm", "test/dev6_negative_res.expected.txt", False),
    ("test/actual/input1.asm", "test/actual/output1.obj", True),
    ("test/actual/input2.asm", "test/actual/output2.obj", True),
    ("test/actual/input3.asm", "test/actual/output3_expected_errors.txt", False),
]

failed = 0
for src, exp, ok in CASES:
    out = os.path.join(tempfile.mkdtemp(), "out.obj")
    p = subprocess.run([sys.executable, MAIN, src, "-o", out], cwd=ROOT,
                       capture_output=True, text=True)
    expected = open(os.path.join(ROOT, exp), newline="").read()
    if ok:
        got = open(out).read() if os.path.exists(out) else None
        good = p.returncode == 0 and got == expected
    else:
        good = p.returncode == 1 and p.stdout == expected and not os.path.exists(out)
    print(("PASS" if good else "FAIL"), src)
    failed += not good
sys.exit(1 if failed else 0)
