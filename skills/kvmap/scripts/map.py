"""Dependency map of a project. Graphify builds the graph; this reads it.

Usage: map.py <project> [--impact TARGET ...] [--depth N] [--ignore FOLDER ...]
TARGET is a symbol, a file, a folder, or path:line.
Exit: 0 done, 1 a target was not found or is ambiguous, 2 no map could be built.
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

STRUCTURE = {"contains", "method", "defines"}
NOT_DEPENDENCY = STRUCTURE | {"rationale_for"}
IGNORE = ["vendor/", "node_modules/", "dist/", "build/", ".git/"]
TEST = re.compile(r"(^|/)(tests?|__tests__|specs?)/|(^|/)test_[^/]*$|[._-](test|spec)\.[^/]+$|Test\.\w+$")
LIMIT = 25


def fail(message):
    print(message)
    sys.exit(2)


def build(project):
    exe = shutil.which("graphify")
    if not exe:
        fail("Graphify is not installed. Install it with: uv tool install graphifyy")
    root = Path(os.environ.get("KVMAP_CACHE") or Path.home() / ".cache" / "kvmap")
    key = hashlib.sha256(str(project).encode()).hexdigest()[:8]
    out = root / f"{project.name}-{key}"
    out.mkdir(parents=True, exist_ok=True)
    # --code-only: local AST, no LLM. --out: nothing is written into the project.
    run = subprocess.run(
        [exe, "extract", str(project), "--code-only", "--no-cluster", "--out", str(out)],
        stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8", errors="replace")
    graph = out / "graphify-out" / "graph.json"
    if run.returncode or not graph.is_file():
        fail("Graphify failed:\n" + (run.stderr or run.stdout)[-1500:])
    return json.loads(graph.read_text(encoding="utf-8"))


def ignored_folders(project, requested):
    """Built-in folders, the ones on the command line, and the optional kwav config."""
    try:
        config = json.loads((project / ".kwav.json").read_text(encoding="utf-8-sig"))
        extra = config.get("ignore", [])
        if not isinstance(extra, list):
            raise ValueError
    except FileNotFoundError:
        extra = []
    except (ValueError, AttributeError):
        print("Warning: .kwav.json could not be read, its ignore list is not applied")
        extra = []
    return ["/" + str(i).replace("\\", "/").strip("/") + "/" for i in IGNORE + requested + extra if str(i).strip("/\\ ")]


class Map:
    def __init__(self, project, graph, ignore):
        self.project = project
        self.nodes = {}
        for n in graph["nodes"]:
            path = (n.get("source_file") or "").replace("\\", "/")
            if not path or n.get("file_type") != "code" or any(i in f"/{path}" for i in ignore):
                continue
            line = re.search(r"\d+", n.get("source_location") or "")
            self.nodes[n["id"]] = {"name": n["label"], "path": path, "line": int(line.group()) if line else 1}
        self.children, self.users = defaultdict(set), defaultdict(dict)
        self.edges = 0
        for e in graph.get("links") or graph.get("edges") or []:
            a, b, kind = e["source"], e["target"], e["relation"]
            if a not in self.nodes or b not in self.nodes or a == b:
                continue
            if kind in STRUCTURE:
                self.children[a].add(b)
            if kind not in NOT_DEPENDENCY:
                self.edges += 1
                sure = e.get("confidence") == "EXTRACTED"
                self.users[b][a] = self.users[b].get(a, False) or sure
        self.files = {n["path"] for n in self.nodes.values()}

    def where(self, i):
        n = self.nodes[i]
        return f"{n['path']}:{n['line']} {n['name']}"

    def order(self, i):
        n = self.nodes[i]
        return n["path"], n["line"], n["name"]

    def resolve(self, target):
        """Return (start nodes, description), or (None, reason)."""
        text = target.replace("\\", "/")
        text = text[2:] if text.startswith("./") else text
        match = re.fullmatch(r"(.+?):(\d+)(?:-\d+)?", text)
        path, line = (match[1], int(match[2])) if match else (text.rstrip("/"), None)
        files = {f for f in self.files if f == path or f.startswith(path + "/")}
        if not files:
            files = {f for f in self.files if f.endswith("/" + path)}
            if len(files) > 1:
                return None, "ambiguous, use one of: " + ", ".join(sorted(files))
        if files and line is None:
            return {i for i, n in self.nodes.items() if n["path"] in files}, f"{len(files)} file(s)"
        if files:
            # ponytail: the graph has no end lines, so this is the nearest symbol above.
            # Top-level code below a function is credited to that function.
            above = [i for i, n in self.nodes.items() if n["path"] in files and n["line"] <= line]
            if not above:
                return None, "no symbol at or above this line"
            best = max(above, key=lambda i: (self.nodes[i]["line"], self.nodes[i]["name"] != Path(path).name))
            return self.within({best}), f"nearest symbol above: {self.where(best)}"
        bare = lambda s: s.strip().lstrip(".").removesuffix("()")
        found = [i for i, n in self.nodes.items() if bare(n["name"]) == bare(target)]
        found = found or [i for i, n in self.nodes.items() if bare(n["name"]).lower() == bare(target).lower()]
        if len(found) > 1:
            places = sorted(found, key=self.order)
            more = f"\n  {len(places) - LIMIT} more" if len(places) > LIMIT else ""
            return None, "ambiguous, use path:line:\n  " + "\n  ".join(map(self.where, places[:LIMIT])) + more
        if not found:
            return None, "not in the map (wrong name, not code, or ignored)"
        return self.within(set(found)), self.where(found[0])

    def within(self, start):
        """Add the members of a class, or the symbols of a file."""
        seen, todo = set(start), list(start)
        while todo:
            for child in self.children[todo.pop()] - seen:
                seen.add(child)
                todo.append(child)
        return seen

    def impact(self, start, depth):
        """Return {node: (distance, sure)}: everything that uses the start nodes."""
        found, layer = {}, {i: True for i in start}
        for distance in range(1, depth + 1):
            following = {}
            for i, sure in layer.items():
                for user, edge in self.users[i].items():
                    if user not in start and user not in found:
                        following[user] = following.get(user, False) or (sure and edge)
            found.update({i: (distance, sure) for i, sure in following.items()})
            layer = following
        return found


def mentions(m, start, found):
    """Files that name the target but have no link to it. Graphify misses some calls and includes."""
    first = min(start, key=m.order)
    own = {m.nodes[i]["path"] for i in start}
    if len(own) > 1:
        return []
    name = m.nodes[first]["name"].lstrip(".").removesuffix("()")
    word = re.compile(r"(?<![\w$])" + re.escape(name) + r"(?!\w)")
    rows = []
    for path in sorted(m.files - own - {m.nodes[i]["path"] for i in found}):
        try:
            text = (m.project / path).read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        hit = word.search(text)
        if hit:
            rows.append(f"{path}:{text.count(chr(10), 0, hit.start()) + 1}")
    return rows


def possible_tests(m, nodes):
    """Test files that name a touched file. Used when the map links no test."""
    stems = {Path(m.nodes[i]["path"]).name.split(".")[0] for i in nodes} - {"index", "main", "__init__"}
    if not stems:
        return []
    word = re.compile(r"(?<!\w)(" + "|".join(map(re.escape, sorted(stems))) + r")(?!\w)")
    rows = []
    for path in sorted(p for p in m.files if TEST.search(p)):
        try:
            if word.search((m.project / path).read_text(encoding="utf-8", errors="replace")):
                rows.append(path)
        except OSError:
            continue
    return rows


def show_impact(m, target, depth):
    start, note = m.resolve(target)
    print(f"\nImpact of {target}")
    if start is None:
        print(f"  {note}")
        return False
    print(f"  {note}")
    found = m.impact(start, depth)
    tests = {i for i in found if TEST.search(m.nodes[i]["path"])}
    code = set(found) - tests
    files = {m.nodes[i]["path"] for i in code}
    print(f"  Used by {len(code)} symbol(s) in {len(files)} file(s), up to {depth} step(s). Tests: {len(tests)}")
    for title, group in (("Direct", {i for i in code if found[i][0] == 1}),
                         ("Indirect", {i for i in code if found[i][0] > 1}), ("Tests", tests)):
        rows = sorted(group, key=m.order)
        if rows:
            print(f"  {title}")
        for i in rows[:LIMIT]:
            print(f"  - {m.where(i)}" + ("" if found[i][1] else " (inferred)"))
        if len(rows) > LIMIT:
            print(f"  - {len(rows) - LIMIT} more")
    maybe = [] if tests else possible_tests(m, start | code)
    if maybe:
        print("  No linked test, but these test files name a touched file (check by hand)")
        for row in maybe[:LIMIT]:
            print(f"  - {row}")
        if len(maybe) > LIMIT:
            print(f"  - {len(maybe) - LIMIT} more")
    named = mentions(m, start, found)
    if named:
        print("  Same name in the text, no link in the map (check by hand)")
        for row in named[:LIMIT]:
            print(f"  - {row}")
        if len(named) > LIMIT:
            print(f"  - {len(named) - LIMIT} more")
    return True


def show_overview(m):
    rows = []
    for i in m.nodes:
        users = {u for u in m.users[i] if not TEST.search(m.nodes[u]["path"])}
        files = {m.nodes[u]["path"] for u in users} - {m.nodes[i]["path"]}
        if users and not TEST.search(m.nodes[i]["path"]):
            rows.append((-len(files), -len(users), m.order(i), i))
    print("Most used (other files, then users)")
    for files, users, _, i in sorted(rows)[:10]:
        print(f"- {m.where(i)}: {-files} other file(s), {-users} user(s)")


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="Dependency map of a project.")
    parser.add_argument("project")
    parser.add_argument("--impact", nargs="+", metavar="TARGET", default=[])
    parser.add_argument("--depth", type=int, choices=range(1, 6), default=2)
    parser.add_argument("--ignore", nargs="+", metavar="FOLDER", default=[], help="folders to leave out of the map")
    args = parser.parse_args()
    project = Path(args.project).resolve()
    if not project.is_dir():
        fail(f"Not a folder: {project}")
    m = Map(project, build(project), ignored_folders(project, args.ignore))
    if not m.nodes:
        fail("No code that can be mapped.")
    print(f"Map: {len(m.files)} files, {len(m.nodes)} symbols, {m.edges} dependencies")
    if not args.impact:
        show_overview(m)
        return 0
    return 0 if all([show_impact(m, t, args.depth) for t in args.impact]) else 1


if __name__ == "__main__":
    sys.exit(main())
