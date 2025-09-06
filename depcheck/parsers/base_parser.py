class BaseParser:
    def parse(self,file_content):
        raise NotImplementedError("Subclasses should implement this method.")
       
    def can_parse(cls,file_content):
        raise NotImplementedError("Subclasses should implement this method.")
    def __init__(self, file_content):
        self.file_content = file_content
        self.parsed_data = self.parse(file_content)
    

