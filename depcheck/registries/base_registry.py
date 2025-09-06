class BaseRegistry:
    def __init__(self, name):
        self.name = name 
        self.packages = {}

    def register_package(self,package_name,version):
        self.packages[package_name] = version

    def get_package_version(self,package_name):
        return self.packages.get(package_name)
        
    def list_packages(self):
        return list(self.packages.keys())
    
    