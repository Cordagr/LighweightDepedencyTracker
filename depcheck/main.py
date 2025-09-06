import os
from rich.progress import Progress
from analyze.analyzer import Analyzer
from reporters.table_reporter import TableReporter
from reporters.json_reporter import JsonReporter
from parsers.node_parser import NodeParser
from parsers.python_parser import PythonParser
from cli import parse_args
from security.osv_client import OSV_Client
from analyze.replacements import ReplacementSuggester
import requests


def detect_dependencies(path):
    parsers = [NodeParser, PythonParser]
    dependencies = []

    stdlib_modules = {
        'os', 'sys', 'argparse', 'json', 'logging', 're', 'math', 'datetime', 'time', 'random', 'itertools', 'functools', 'collections', 'subprocess', 'threading', 'multiprocessing', 'shutil', 'glob', 'pathlib', 'pickle', 'copy', 'traceback', 'types', 'enum', 'typing', 'unittest', 'doctest', 'http', 'email', 'socket', 'ssl', 'hashlib', 'hmac', 'base64', 'struct', 'ctypes', 'csv', 'configparser', 'getopt', 'inspect', 'pprint', 'platform', 'tempfile', 'uuid', 'webbrowser', 'xml', 'zipfile', 'tarfile', 'statistics', 'string', 'textwrap', 'calendar', 'codecs', 'contextlib', 'dataclasses', 'decimal', 'fractions', 'heapq', 'json', 'locale', 'numbers', 'queue', 'signal', 'sqlite3', 'trace', 'weakref', 'wsgiref', 'abc', 'array', 'bisect', 'cProfile', 'cStringIO', 'cPickle', 'cmd', 'code', 'colorsys', 'compileall', 'concurrent', 'curses', 'dbm', 'difflib', 'dis', 'distutils', 'filecmp', 'fileinput', 'formatter', 'fpectl', 'ftplib', 'getpass', 'grp', 'gzip', 'imp', 'io', 'json', 'mailbox', 'mailcap', 'mimetypes', 'modulefinder', 'msilib', 'netrc', 'nntplib', 'optparse', 'os', 'parser', 'pipes', 'pkgutil', 'platform', 'plistlib', 'poplib', 'posix', 'pstats', 'pty', 'pwd', 'pyclbr', 'pydoc', 'Queue', 'quopri', 'resource', 'rlcompleter', 'runpy', 'sched', 'select', 'selectors', 'shelve', 'shlex', 'signal', 'SimpleHTTPServer', 'SimpleXMLRPCServer', 'site', 'smtpd', 'smtplib', 'sndhdr', 'socket', 'SocketServer', 'spwd', 'stat', 'string', 'StringIO', 'stringprep', 'struct', 'sunau', 'symbol', 'tabnanny', 'telnetlib', 'tempfile', 'termios', 'test', 'textwrap', 'thread', 'threading', 'time', 'timeit', 'tkinter', 'token', 'tokenize', 'trace', 'traceback', 'tty', 'turtle', 'types', 'typing', 'unittest', 'urllib', 'uuid', 'warnings', 'wave', 'weakref', 'webbrowser', 'winreg', 'winsound', 'wsgiref', 'xdrlib', 'xml', 'xmlrpc', 'zipfile', 'zipimport', 'zlib'
    }
    
    parent_path = os.path.abspath(os.path.join(path, os.pardir))
    for fname in ["requirements.txt", "package.json"]:
        fpath = os.path.join(parent_path, fname)
        if os.path.isfile(fpath):
            with open(fpath, "r", encoding="utf-8") as f:
                content = f.read()
            for parser_cls in parsers:
                if parser_cls.can_parse(content, file_name=fname):
                    parser = parser_cls(content)
                    for dep in parser.parsed_data:
                        name = dep["name"]
                        if name and name not in stdlib_modules and not name.startswith("if ") and not name.startswith("for "):
                            dependencies.append((name, dep["version"], dep["ecosystem"]))
    
    for root, _, files in os.walk(path):
        for fname in files:
            if fname == "requirements.txt" or fname == "package.json":
                fpath = os.path.join(root, fname)
                
                if fpath == os.path.join(parent_path, fname):
                    continue
                with open(fpath, "r", encoding="utf-8") as f:
                    content = f.read()
                for parser_cls in parsers:
                    if parser_cls.can_parse(content, file_name=fname):
                        parser = parser_cls(content)
                        for dep in parser.parsed_data:
                            name = dep["name"]
                            if name and name not in stdlib_modules and not name.startswith("if ") and not name.startswith("for "):
                                dependencies.append((name, dep["version"], dep["ecosystem"]))
    return dependencies


def fetch_latest_version(package_name, ecosystem="PyPI"):
    """Fetch latest version from registry (PyPI for Python, npm for Node)."""
    if ecosystem == "PyPI":
        url = f"https://pypi.org/pypi/{package_name}/json"
        resp = requests.get(url, timeout=5)
        if resp.status_code == 200 and resp.content:
            try:
                return resp.json().get("info", {}).get("version")
            except Exception:
                return None
    elif ecosystem == "npm":
        url = f"https://registry.npmjs.org/{package_name}/latest"
        resp = requests.get(url, timeout=5)
        if resp.status_code == 200 and resp.content:
            try:
                return resp.json().get("version")
            except Exception:
                return None
    return None


def main():
    args = parse_args()

   
    run_path = args.path
    if os.path.basename(run_path) == "depcheck":
        run_path = os.path.abspath(os.path.join(run_path, os.pardir))

    dependencies = detect_dependencies(run_path)
    if not dependencies:
        print("No dependencies detected in project.")
        return

    osv = OSV_Client()
    suggester = ReplacementSuggester()

    registry_info = {}
    security_advisories = {}

    #  Step 2: Query APIs for each dependency
    for dep in dependencies:
        # dep should look like ("package_name", "version", "ecosystem")
        name, version, ecosystem = dep

        # Latest version
        latest = fetch_latest_version(name, ecosystem)
        registry_info[name] = {"latest_version": latest}

        # Vulnerabilities from OSV
    vulns = osv.query_vulnerabilities(name, version)
    security_advisories[name] = [v.get("id") for v in vulns] if vulns else []

    #  Step 3: Generate replacement suggestions
    replacement_suggestions = suggester.run(dependencies)

    #    Step 4: Run Analyzer
    analyzer = Analyzer(
        dependencies=dependencies,
        registry_info=registry_info,
        security_advisories=security_advisories,
        replacement_suggestions=replacement_suggestions,
    )
    results = analyzer.analyze()

    #  Step 4: Report results
    if args.reporter == "json":
        JsonReporter().report(results)
    else:
        TableReporter().report(results)

    # Step 5: Generate updated requirements.txt
    updated_lines = []
    outdated_count = 0
    vulnerable_count = 0
    for res in results:
        dep = res["dependency"]
        name = dep["name"]
        latest_version = registry_info.get(name, {}).get("latest_version")
        suggestion = res.get("replacement_suggestion")
        if res["is_outdated"]:
            outdated_count += 1
        if res["has_vulnerabilities"]:
            vulnerable_count += 1
        
        if suggestion and "Alternative:" in suggestion:
            alt = suggestion.split("Alternative:")[-1].strip()
            alt_latest = registry_info.get(alt, {}).get("latest_version")
            if alt_latest:
                updated_lines.append(f"{alt}=={alt_latest}")
            else:
                updated_lines.append(f"{alt}")
        elif latest_version:
            updated_lines.append(f"{name}=={latest_version}")
        else:
            updated_lines.append(f"{name}=={dep['version']}")
    updated_path = os.path.join(os.getcwd(), "requirements.updated.txt")
    with open(updated_path, "w", encoding="utf-8") as f:
        f.write("\n".join(updated_lines) + "\n")
    print(f"\nUpdated requirements file generated: {updated_path}")

    # Terminal health summary
    print("\n================ Dependency Health Summary ================")
    print(f"Total dependencies: {len(results)}")
    with Progress() as progress:
        progress.add_task("[red]Outdated", total=len(results), completed=outdated_count)
        progress.add_task("[yellow]Vulnerable", total=len(results), completed=vulnerable_count)
    print("==========================================================\n")

    print("Analysis completed")


if __name__ == "__main__":
    main()
