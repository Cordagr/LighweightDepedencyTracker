# Use osc.dev API
import requests
import logging 
class OSV_Client:
    def __init__(self):
        self.base_url = "https://api.osv.dev/v1/query"
    def query_vulnerabilities(self,package_name,version):
        """
        Query OSV for vulnurabilities of a given package and version
        Args:
        package_name(str): Name of package
        version(str): version of package
        returns (dict): A dictionary containing vulnerability information
        """
        payload = {
            "package": {
                "name": package_name,
                "ecosystem": self.detect_ecosystem(package_name)
            },
            "version": version
        }
        try:
            response = requests.post(self.base_url,json=payload,timeout=5)
            response.raise_for_status()
            data = response.json()
            return data.get("vulns",[])
        except requests.RequestException as e:
            logging.error(f"Error querying OSV for {package_name} {version}: {e}")
        except ValueError as e:
            logging.error(f"Error parsing OSV response for {package_name} {version}: {e}")
        return []

    def detect_ecosystem(self,package_name):
        """
        A simple heuristic to detect the ecosystem based on package name.
        This can be improved with more sophisticated logic or a mapping.
        """
        if "-" in package_name or "_" in package_name:
            return "PyPI"
        else:
            return "npm"
        return "unknown"
    
    def is_vulnerable(self,package_name,version):
        vulns = self.query_vulnerabilities(package_name,version)
        return len(vulns) > 0
    
    def query_multiple(self,dependencies):
        results = {}
        for dep in dependencies:
            name = dep.get("name")
            version = dep.get("version")
            if name and version:
                vulns = self.query_vulnerabilities(name,version)
                results[name] = vulns
        return results

    


