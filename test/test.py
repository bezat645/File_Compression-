# Runs all the required tests. Usage: python tests/test.py
import os
import subprocess
import sys

# work inside the tests folder, the program is in ../src
os.chdir(os.path.dirname(os.path.abspath(__file__)))
os.makedirs("files", exist_ok=True)
HUFF = os.path.join("..", "src", "huff.py")

failed = 0


def run(command, source, target):
    # every call is a new process, so decompress only has the .huf file
    return subprocess.run([sys.executable, HUFF, command, source, target],
                          capture_output=True, text=True)


def read(path):
    with open(path, "rb") as f:
        return f.read()


def write(path, data):
    with open(path, "wb") as f:
        f.write(data)


def check(name, passed):
    global failed
    print("PASS" if passed else "FAIL", name)
    if not passed:
        failed += 1


cases = {
    "empty": b"",
    "repeated": b"A" * 1000,
    "banana": b"BANANA",
    "abcd": b"ABCD",
    "binary": bytes(range(256)),
    "banana1000": b"BANANA" * 1000,
}

archives = {}
for name, data in cases.items():
    original = "files/" + name + ".bin"
    packed = "files/" + name + ".huf"
    restored = "files/" + name + ".out"
    write(original, data)

    first = run("compress", original, packed)
    second = run("decompress", packed, restored)
    ok = first.returncode == 0 and second.returncode == 0
    check(name + ": restored file is identical", ok and read(restored) == data
          and read(original) == data)
    archives[name] = read(packed)

    saved = "N/A"
    if data:
        saved = f"{100 * (1 - len(archives[name]) / len(data)):.2f}%"
    print("     original", len(data), "archive", len(archives[name]), "saved", saved)

check("empty archive is 7 bytes", len(archives["empty"]) == 7)
check("repeated byte has no payload", archives["repeated"] == b"HUF1\n1\n65 1000\n")
check("BANANA header and payload match",
      archives["banana"] == b"HUF1\n3\n65 3\n66 1\n78 2\n\x9b\x00")
check("ABCD payload is 1B",
      archives["abcd"] == b"HUF1\n4\n65 1\n66 1\n67 1\n68 1\n\x1b")
check("BANANA x1000 is below 6000 bytes", len(archives["banana1000"]) < 6000)

good = archives["banana"]
damaged = {
    "bad_signature": good.replace(b"HUF1", b"HUF2"),
    "missing_line": good.replace(b"66 1\n", b""),
    "short_payload": good[:-1],
}
for name, data in damaged.items():
    packed = "files/" + name + ".huf"
    restored = "files/" + name + ".out"
    write(packed, data)
    if os.path.exists(restored):
        os.remove(restored)
    result = run("decompress", packed, restored)
    check(name + " gives an error",
          result.returncode != 0 and not os.path.exists(restored))
    print("    ", result.stdout.strip())

print("All tests passed" if failed == 0 else f"{failed} test(s) failed")
sys.exit(1 if failed else 0)