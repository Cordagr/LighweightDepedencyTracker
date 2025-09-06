import requests
import logging
from devcheck.registries.base_registry import BaseRegistry

class NpmRegistry:
    """Registry client for fetching package mettadata from npm.""" 
    def __init__(self):
        super().__init__()

    def get_package_info(self, package_name:str):
        """
        Fetch metadata for a package from npm

        Args:
            package_name(str): Name of package

         Returns:
            dict | None: { 'name': str, 'version': str } or None if error.
        """
        url = f"https://registry.npmjs.org/{package_name}"
        try:
            response = requests.get(url,timeout=5)
            response.raise_for_status()
            data = response.json()
            version = data.get("dist-tags",{}).get("latest")
            return {"name": package_name, "version":version}
        except requests.RequestException as e:
            logging.error(f"Error fetching package info for {package_name}: {e}")
        except ValueError as e:  
            logging.error(f"Error parsing JSON for {package_name}: {e}")

        return None

