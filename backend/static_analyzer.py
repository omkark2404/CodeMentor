import subprocess
import tempfile
import os
import json
import shutil
import re

def run_linter(code, language):
    with tempfile.TemporaryDirectory() as tmpdir:
        file_path = os.path.join(tmpdir, f'snippet.{_get_extension(language)}')
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(code)

        if language == "javascript":
            # 1) ESLint if available
            if _cmd_exists('eslint'):
                try:
                    result = subprocess.check_output(['eslint', '--format', 'json', file_path])
                    return json.loads(result)
                except Exception:
                    pass
            # 2) Simple heuristics as fallback (syntax-ish)
            warnings = []
            try:
                with open(file_path, 'r', encoding='utf-8') as jf:
                    for i, line in enumerate(jf, start=1):
                        t = line.strip()
                        if not t or t.startswith('//'):
                            continue
                        if not (t.endswith(';') or t.endswith('{') or t.endswith('}') or t.endswith(':')):
                            warnings.append(f"Line {i}: Missing semicolon or block delimiter")
            except Exception:
                pass
            hints = [] if _cmd_exists('eslint') else ["Install ESLint for richer JS analysis"]
            return {"errors": [], "warnings": warnings, "tooling_hints": hints}
        elif language == "python":
            # 1) pylint if available
            try:
                from pylint.lint import Run
                from pylint.reporters.json_reporter import JSONReporter
                reporter = JSONReporter()
                Run([file_path], reporter=reporter, do_exit=False)
                return getattr(reporter, 'messages', [])
            except Exception:
                pass
            # 2) ast.parse fallback
            errors = []
            warnings = []
            try:
                import ast
                with open(file_path, 'r', encoding='utf-8') as pf:
                    src = pf.read()
                try:
                    ast.parse(src)
                except SyntaxError as se:
                    errors.append(f"SyntaxError at line {se.lineno}: {se.msg}")
                # bare except heuristic
                for i, line in enumerate(src.splitlines(), start=1):
                    if re.search(r'^\s*except\s*:\s*$', line):
                        warnings.append(f"Line {i}: Bare except detected")
            except Exception:
                pass
            hints = []
            try:
                import pylint  # noqa: F401
            except Exception:
                hints.append("Install pylint for richer Python analysis")
            return {"errors": errors, "warnings": warnings, "tooling_hints": hints}
        elif language in ["c", "cpp"]:
            return _analyze_c_cpp(file_path, language)
        elif language == "csharp":
            # 1) csharpier if available
            if _cmd_exists('dotnet'):
                try:
                    result = subprocess.check_output(['dotnet', 'csharpier', '--check', file_path])
                    return {"warnings": result.decode(errors='ignore').splitlines()}
                except Exception:
                    pass
            # 2) csc syntax check
            if _cmd_exists('csc'):
                try:
                    subprocess.check_output(['csc', '/nologo', '/t:library', file_path], stderr=subprocess.STDOUT)
                except subprocess.CalledProcessError as e:
                    out = e.output.decode(errors='ignore') if e.output else ''
                    return {"errors": [ln for ln in out.splitlines() if ln.strip()]}
                except Exception:
                    pass
            return {"errors": [], "warnings": [], "tooling_hints": ["Install dotnet + analyzers or csc for C# analysis"]}
        elif language == "java":
            # 1) Checkstyle if available
            checkstyle_jar = '/usr/local/lib/checkstyle-10.3.3-all.jar'
            if os.path.exists(checkstyle_jar) and _cmd_exists('java'):
                try:
                    result = subprocess.check_output(['java', '-jar', checkstyle_jar, '-c', '/google_checks.xml', '-f', 'xml', file_path])
                    return {"warnings": result.decode(errors='ignore').splitlines()}
                except Exception:
                    pass
            # 2) javac lint
            if _cmd_exists('javac'):
                try:
                    subprocess.check_output(['javac', '-Xlint', file_path], stderr=subprocess.STDOUT)
                except subprocess.CalledProcessError as e:
                    out = e.output.decode(errors='ignore') if e.output else ''
                    return {"errors": [ln for ln in out.splitlines() if ln.strip()]}
                except Exception:
                    pass
            return {"errors": [], "warnings": [], "tooling_hints": ["Install Checkstyle or JDK (javac) for Java analysis"]}
        elif language == "r":
            # 1) lintr if available
            if _cmd_exists('R'):
                try:
                    r_script = f'library(lintr); lints <- lint("{file_path}"); print(toJSON(lints, auto_unbox=TRUE))'
                    result = subprocess.check_output(['R', '--slave', '-e', r_script])
                    return json.loads(result.decode())
                except Exception:
                    pass
            # 2) simple bracket balance check
            warnings = []
            try:
                with open(file_path, 'r', encoding='utf-8') as rf:
                    src = rf.read()
                if src.count('(') != src.count(')') or src.count('{') != src.count('}'):
                    warnings.append('Unbalanced parentheses/braces detected')
            except Exception:
                pass
            return {"errors": [], "warnings": warnings, "tooling_hints": ["Install R + lintr for R analysis"]}
        elif language == "rust":
            # 1) cargo clippy
            if _cmd_exists('cargo'):
                try:
                    os.system(f'cd {tmpdir} && cargo init --lib --quiet')
                    with open(os.path.join(tmpdir, 'src/lib.rs'), 'w', encoding='utf-8') as f:
                        f.write(code)
                    result = subprocess.check_output(['cargo', 'clippy', '--message-format=json'], cwd=tmpdir)
                    return json.loads(result)
                except Exception:
                    pass
            # 2) rustc metadata compile
            if _cmd_exists('rustc'):
                try:
                    subprocess.check_output(['rustc', '--emit=metadata', file_path], stderr=subprocess.STDOUT)
                except subprocess.CalledProcessError as e:
                    out = e.output.decode(errors='ignore') if e.output else ''
                    return {"errors": [ln for ln in out.splitlines() if ln.strip()]}
                except Exception:
                    pass
            return {"errors": [], "warnings": [], "tooling_hints": ["Install Rust (cargo/rustc) for Rust analysis"]}
    return {"errors": [], "warnings": [], "tooling_hints": ["No analysis tools available for this language on server"]}

def _get_extension(language):
    exts = {"c": "c", "cpp": "cpp", "csharp": "cs", "python": "py", "java": "java", "javascript": "js", "r": "R", "rust": "rs"}
    return exts.get(language, "txt")


def _cmd_exists(cmd: str) -> bool:
    return shutil.which(cmd) is not None


def _analyze_c_cpp(file_path: str, language: str):
    """Best-effort analysis for C/C++ across platforms.
    Order: clang-tidy -> cpplint -> compiler syntax check -> empty.
    """
    warnings = []
    errors = []

    # 1) clang-tidy (LLVM)
    ext = 'c' if language == 'c' else 'cpp'
    if _cmd_exists('clang-tidy'):
        try:
            result = subprocess.check_output(
                ['clang-tidy', '-quiet', '-checks=*', file_path, '--', f'-x{ext}'],
                stderr=subprocess.STDOUT
            )
            warnings.extend([line for line in result.decode(errors='ignore').splitlines() if line.strip()])
            return {"warnings": warnings}
        except subprocess.CalledProcessError as e:
            out = e.output.decode(errors='ignore') if e.output else ''
            # clang-tidy writes diagnostics to stdout; capture anyway
            if out:
                warnings.extend([line for line in out.splitlines() if line.strip()])
                return {"warnings": warnings}
        except Exception:
            pass

    # 2) cpplint (pip install cpplint) — portable, style + simple error hints
    if _cmd_exists('cpplint'):
        try:
            proc = subprocess.run(['cpplint', file_path], capture_output=True, text=True)
            # cpplint prints to stderr
            lint_output = (proc.stderr or '').splitlines()
            warnings.extend([line for line in lint_output if line.strip()])
            if warnings:
                return {"warnings": warnings}
        except Exception:
            pass

    # 3) Compiler syntax check (g++/clang++)
    compiler = 'g++' if _cmd_exists('g++') else ('clang++' if _cmd_exists('clang++') else None)
    if compiler:
        try:
            subprocess.check_output([compiler, '-fsyntax-only', file_path], stderr=subprocess.STDOUT)
        except subprocess.CalledProcessError as e:
            out = e.output.decode(errors='ignore') if e.output else ''
            errors.extend([line for line in out.splitlines() if line.strip()])
            return {"errors": errors}
        except Exception:
            pass

    # 4) Nothing available — return empty with hint
    return {"warnings": [], "errors": []}


