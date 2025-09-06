# Parse Node.js package json files
import json
import logging
from parsers.base_parser import BaseParser

class NodeParser(BaseParser):
    @classmethod
    def can_parse(cls, file_content, file_name=None):
        return '"dependencies"' in file_content or '"devDependencies"' in file_content

    def parse(self, file_content):
        try:
            data = json.loads(file_content)
            dependencies = data.get("dependencies", {})
            dev_dependencies = data.get("devDependencies", {})
            # Return list of {name, version, ecosystem}
            all_deps = [
                {"name": name, "version": version, "ecosystem": "npm"}
                for name, version in {**dependencies, **dev_dependencies}.items()
            ]
            return all_deps
        except json.JSONDecodeError as e:
            logging.error(f"Error parsing JSON: {e}")
            return []
