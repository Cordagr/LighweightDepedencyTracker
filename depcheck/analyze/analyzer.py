# The Analyzer takes:
# Dependencies from your project (parsed from requirements.txt, package.json, etc.).
##Registry info (latest versions, metadata).
#Security advisories (from OSV.dev or GitHub advisories).
#(Optional) Replacement suggestions (from your curated rules).
#And then it compares & evaluates each dependency.


class Analyzer:
    def __init__(self,dependencies,registry_info,security_advisories,replacement_suggestions=None):
        self.dependencies = dependencies
        self.registry_info = registry_info 
        self.security_advisories = security_advisories
        self.replacement_suggestions = replacement_suggestions if replacement_suggestions else {} 
    def analyze(self):
        results = []
        for dep in self.dependencies:
            name, version, ecosystem = dep
            result = {
                "dependency": {
                    "name": name,
                    "version": version if version is not None else "N/A",
                    "ecosystem": ecosystem
                },
                "is_outdated": False,
                "has_vulnerabilities": False,
                "replacement_suggestion": None
            }
            # Check if outdated
            latest_version = self.registry_info.get(name, {}).get("latest_version")
            if latest_version and version != latest_version:
                result["is_outdated"] = True
            # Check for vulnerabilities
            vulnerabilities = self.security_advisories.get(name, [])
            if vulnerabilities:
                result["has_vulnerabilities"] = True
            # Check for replacement suggestions
            if name in self.replacement_suggestions:
                result["replacement_suggestion"] = self.replacement_suggestions[name]
            results.append(result)
        return results

    def report(self,analysis_results):
        for res in analysis_results:
            print(f"Dependency: {res['dependency']['name']}@{res['dependency']['version']}")
            if res['is_outdated']:
                print("-Status: Outdated")
            else:
                print("-Status: Up-to-date")
            if res['has_vulnerabilities']:
                print("-Vulnerabilities: Yes")
            else:
                print("-Vulnerabilities: None")
            if res['replacement_suggestion']:
                print(f"-Replacement Suggestion: {res['replacement_suggestion']}")
        return 
    
    def run(self):
        analysis_results = self.analyze() 
        self.report(analysis_results)
        print("Analysis completed")
    
    


    

