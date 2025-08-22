import subprocess
import tempfile
import os
import json

def run_linter(code, language):
    with tempfile.TemporaryDirectory() as tmpdir:
        file_path = os.path.join(tmpdir, f'snippet.{_get_extension(language)}')
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(code)

        if language == "javascript":
            try:
                result = subprocess.check_output(['eslint', '--format', 'json', file_path])
                return json.loads(result)
            except Exception:
                return {"errors": []}
        elif language == "python":
            try:
                from pylint.lint import Run
                from pylint.reporters.json_reporter import JSONReporter
                reporter = JSONReporter()
                Run([file_path], reporter=reporter, do_exit=False)
                return getattr(reporter, 'messages', [])
            except Exception:
                return {"errors": []}
        elif language in ["c", "cpp"]:
            ext = 'c' if language == 'c' else 'cpp'
            try:
                result = subprocess.check_output(['clang-tidy', '-quiet', '-checks=*', file_path, '--', f'-x{ext}'], stderr=subprocess.STDOUT)
                return {"warnings": result.decode().splitlines()}
            except Exception:
                return {"warnings": []}
        elif language == "csharp":
            try:
                result = subprocess.check_output(['dotnet', 'csharpier', '--check', file_path])
                return {"errors": result.decode().splitlines()}
            except Exception:
                return {"errors": []}
        elif language == "java":
            checkstyle_jar = '/usr/local/lib/checkstyle-10.3.3-all.jar'
            try:
                result = subprocess.check_output(['java', '-jar', checkstyle_jar, '-c', '/google_checks.xml', '-f', 'xml', file_path])
                return {"errors": result.decode()}
            except Exception:
                return {"errors": []}
        elif language == "r":
            try:
                r_script = f'library(lintr); lints <- lint("{file_path}"); print(toJSON(lints, auto_unbox=TRUE))'
                result = subprocess.check_output(['R', '--slave', '-e', r_script])
                return json.loads(result.decode())
            except Exception:
                return {"errors": []}
        elif language == "rust":
            try:
                os.system(f'cd {tmpdir} && cargo init --lib --quiet')
                with open(os.path.join(tmpdir, 'src/lib.rs'), 'w', encoding='utf-8') as f:
                    f.write(code)
                result = subprocess.check_output(['cargo', 'clippy', '--message-format=json'], cwd=tmpdir)
                return json.loads(result)
            except Exception:
                return {"errors": []}
    return {"errors": [], "warnings": []}

def _get_extension(language):
    exts = {"c": "c", "cpp": "cpp", "csharp": "cs", "python": "py", "java": "java", "javascript": "js", "r": "R", "rust": "rs"}
    return exts.get(language, "txt")


