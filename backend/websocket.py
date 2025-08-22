from flask_socketio import Namespace, emit
import analyzer

class AnalysisNamespace(Namespace):
    def on_connect(self):
        pass

    def on_disconnect(self):
        pass

    def on_analyze(self, data):
        code = data.get('code', '')
        language = data.get('language', 'python')
        emit('progress', {'status': 'Analyzing static...'})
        _ = analyzer.static_analyzer.run_linter(code, language) if hasattr(analyzer, 'static_analyzer') else {}
        emit('progress', {'status': 'Running ML model...'})
        results = analyzer.analyze_code(code, language)
        emit('results', results)


