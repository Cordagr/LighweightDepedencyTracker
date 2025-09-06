import requests
import logging
from devcheck.registries.base_registry import BaseRegistry

class PyPiRegistry(BaseRegistry):
    """Registry client for fetching package metadata from PyPI."""

    def __init__(self):
        super().__init__()  

    def get_package_info(self, package_name: str):
        """
        Fetch metadata for a package from PyPI.
        
        Args:
            package_name (str): Name of the package.

        Returns:
            dict | None: { 'name': str, 'version': str } or None if error.
        """
        url = f"https://pypi.org/pypi/{package_name}/json"
        try:
            response = requests.get(url, timeout=5)
            response.raise_for_status()
            data = response.json()
            version = data.get("info", {}).get("version")
            return {"name": package_name, "version": version}
        except requests.RequestException as e:
            logging.error(f"Error fetching package info for {package_name}: {e}")
        except ValueError as e: 
            logging.error(f"Error parsing JSON for {package_name}: {e}")

        return None
