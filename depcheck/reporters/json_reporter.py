import json
from analyze.analyzer import Analyzer

class JsonReporter:
    def report(self, analysis_results):
        json_output = json.dumps(analysis_results, indent=4)
        print(json_output)
        return json_output

    def run(self, analysis_results):
        Analyzer().run()
        self.report(analysis_results)
        print("Analysis completed (JSON)")
        
    def __init__(self):
        pass
