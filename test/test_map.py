"""Runs map.py with the real Graphify on a small project. Needs graphify on PATH."""
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from itertools import count
from pathlib import Path

SCRIPT = Path(__file__).parent.parent / "skills" / "kvmap" / "scripts" / "map.py"
FILES = {
    "src/money.py": "def total(x):\n    return x\n\n\ndef unused():\n    return 1\n",
    "src/invoice.py": "from money import total\n\n\ndef invoice(x):\n    return total(x)\n",
    "src/page.py": "from invoice import invoice\n\n\ndef page():\n    return invoice(1)\n",
    "src/a.py": "def same():\n    return 1\n",
    "src/b.py": "def same():\n    return 2\n",
    "tests/test_money.py": "from money import total\n\n\ndef test_total():\n    assert total(1) == 1\n",
    "php/db.php": "<?php\nfunction db() { return 1; }\n",
    "php/page.php": "<?php\nrequire_once __DIR__ . '/db.php';\necho db();\n",
    "lib/voice.py": "def speak():\n    return 1\n",
    "tests/test_voice.py": "import sys\nsys.path.insert(0, 'lib')\nimport voice\n\n\ndef test_it():\n    voice.speak()\n",
    "legacy/old.py": "def ancient():\n    return 1\n",
    ".kwav.json": '{"ignore": ["legacy/"]}',
}


def main():
    number = count()
    with tempfile.TemporaryDirectory() as tmp:
        project = Path(tmp) / "project"
        for name, text in FILES.items():
            (project / name).parent.mkdir(parents=True, exist_ok=True)
            (project / name).write_text(text, encoding="utf-8")

        def run(*args, code=0, cache="main", **env):
            r = subprocess.run([sys.executable, "-I", str(SCRIPT), str(project), *args], capture_output=True,
                               encoding="utf-8", env={**os.environ, "KVMAP_CACHE": str(Path(tmp) / cache), **env})
            assert r.returncode == code, (args, r.returncode, r.stdout, r.stderr)
            return r.stdout

        # Independent runs go side by side, each with its own cache.
        with ThreadPoolExecutor(4) as pool:
            def start(*args, code=0):
                return pool.submit(run, *args, code=code, cache=f"cache{next(number)}")

            overview = start()
            total = start("--impact", "total")
            shallow = start("--impact", "total", "--depth", "1")
            line = start("--impact", "src/money.py:2")
            unused = start("--impact", "src/money.py:6")
            path = start("--impact", "src/money.py")
            windows = start("--impact", ".\\src\\money.py")
            suffix = start("--impact", "money.py")
            php_file = start("--impact", "php/db.php")
            php_call = start("--impact", "php/db.php:2")
            hidden_test = start("--impact", "speak")
            same = start("--impact", "same", code=1)
            nope = start("--impact", "nope", code=1)
            ignored = start("--impact", "ancient", code=1)
            flag = start("--impact", "speak", "--ignore", "lib/", code=1)
            mixed = start("--impact", "nope", "total", code=1)

        assert "src/money.py:1 total()" in overview.result()
        out = total.result()
        direct, rest = out.split("  Indirect\n")
        indirect, tests = rest.split("  Tests\n")
        assert "invoice()" in direct and "page()" in indirect and "test_total()" in tests, out
        assert "test_total" not in direct + indirect, out
        assert "Indirect" not in shallow.result()
        assert "money.py:1 total()" in line.result()
        assert "Used by 0 symbol(s)" in unused.result()
        assert "invoice()" in path.result()
        assert "invoice()" in windows.result()
        assert "1 file(s)" in suffix.result()
        # Graphify may miss these links. The file must be listed either way.
        assert "php/page.php:" in php_file.result()
        assert "php/page.php:" in php_call.result()
        assert "Same name" not in unused.result()
        assert "tests/test_voice.py" in hidden_test.result()
        out = same.result()
        assert "ambiguous" in out and "src/a.py:1" in out and "src/b.py:1" in out, out
        assert "not in the map" in nope.result()
        assert "not in the map" in ignored.result()
        assert "not in the map" in flag.result()
        assert "invoice()" in mixed.result()

        # These share one cache, so they run in order.
        run()
        # The map follows the code, and the project stays as it was.
        (project / "src/invoice.py").write_text("def invoice(x):\n    return x\n", encoding="utf-8")
        (project / "src/b.py").unlink()
        assert "Used by 0 symbol(s)" in run("--impact", "total")
        run("--impact", "same")
        left = {p.relative_to(project).as_posix() for p in project.rglob("*") if p.is_file()}
        assert left == set(FILES) - {"src/b.py"}, left

        assert "not installed" in run(code=2, PATH="")
    print("ok")


if __name__ == "__main__":
    main()
