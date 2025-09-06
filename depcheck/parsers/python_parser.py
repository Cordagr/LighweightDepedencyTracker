from parsers.base_parser import BaseParser

class PythonParser(BaseParser):
    @classmethod
    def can_parse(cls, file_content, file_name=None):
      
        if file_name and file_name.endswith("requirements.txt"):
            return True
        return "import " in file_content or "from " in file_content

    def parse(self, file_content):
        imports = []
        lines = file_content.splitlines()
        for line in lines:
            line = line.strip()
           
            if line and not line.startswith("#") and ("==" in line or ">=" in line or "<=" in line):
                for sep in ["==", ">=", "<="]:
                    if sep in line:
                        pkg, ver = line.split(sep, 1)
                        imports.append({"name": pkg.strip(), "version": ver.strip(), "ecosystem": "PyPI"})
                        break
            elif line.startswith("import "):
                parts = line.split()
                if len(parts) > 1:
                    imports.append({"name": parts[1].split(".")[0], "version": None, "ecosystem": "PyPI"})
            elif line.startswith("from "):
                parts = line.split()
                if len(parts) > 1:
                    imports.append({"name": parts[1].split(".")[0], "version": None, "ecosystem": "PyPI"})
        return imports
