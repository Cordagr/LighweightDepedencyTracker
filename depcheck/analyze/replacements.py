from security.osv_client import OSV_Client

class ReplacementSuggester:
    def __init__(self):
        self.suggestions = {}
        self.client = OSV_Client()

       
        self.curated_replacements = {
            "requests": "httpx",
            "flask": "fastapi",
        }

    def suggest_replacements(self, dependency_list):
        suggestions = {}

        for dep in dependency_list:
            name, version, ecosystem = dep

            # Query OSV for vulnerabilities
            vulns = self.client.query_vulnerabilities(name, version)

            fixed_versions = []
            if vulns:
                for vuln in vulns:
                    for affected in vuln.get("affected", []):
                        for r in affected.get("ranges", []):
                            for event in r.get("events", []):
                                if "fixed" in event:
                                    fixed_versions.append(event["fixed"])

            # Suggest upgrade if vulnerable
            if fixed_versions:
                suggestions[name] = f"Upgrade {name} {version} → {fixed_versions[0]} or later."
            elif vulns:
                suggestions[name] = f"{name} {version} is vulnerable — no fix available yet."
            else:
                # Suggest upgrade for outdated packages (generic)
                suggestions[name] = f"Consider upgrading {name} to the latest version."

            # Curated alternative (if exists)
            if name in self.curated_replacements:
                alt = self.curated_replacements[name]
                suggestions[name] += f" Alternative: {alt}"
                suggestions[name] += f" Consider migrating to {alt}."

        return suggestions

    def run(self, dependency_list):
        self.suggestions = self.suggest_replacements(dependency_list)
        return self.suggestions
