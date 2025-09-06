from analyze.analyzer import Analyzer
class TableReporter:
    def report(self, analysis_results):
        print(f"{'Dependency':<30} {'Version':<15} {'Status':<10} {'Vulnerabilities':<15} {'Replacement Suggestion':<25}")
        print("="*95)
        for res in analysis_results:
            dep = res['dependency']
            status = "Outdated" if res['is_outdated'] else "Up-to-date"
            vulns = "Yes" if res['has_vulnerabilities'] else "None"
            suggestion = res['replacement_suggestion'] if res['replacement_suggestion'] else "N/A"
            print(f"{dep['name']:<30} {str(dep.get('version', 'N/A')):<15} {status:<10} {vulns:<15} {suggestion:<25}")
        return    
    
    def run(self, analysis_results):
        self.report(analysis_results)
        print("Analysis completed")
    
    def __init__(self):
        pass 
        