import vertexai
from vertexai.generative_models import GenerativeModel, GenerationConfig
import json

class AppPlanner:
    def __init__(self, project_id, location="us-central1"):
        vertexai.init(project=project_id, location=location)
        self.model = GenerativeModel("gemini-1.5-pro")

    def create_spec(self, intent: str):
        prompt = f"""
        You are a senior Flutter architect. Based on the user intent, create a detailed app specification in JSON format.
        User Intent: {intent}
        
        The JSON must follow this schema:
        {{
          "app_name": "string",
          "description": "string",
          "features": [{{ "key": "string", "screens": ["string"] }}],
          "models": [{{ "name": "string", "fields": [{{ "name": "string", "type": "string" }}] }}],
          "packages": ["string"]
        }}
        
        Return ONLY the JSON.
        """
        response = self.model.generate_content(
            prompt,
            generation_config=GenerationConfig(response_mime_type="application/json")
        )
        return json.loads(response.text)

class CodeGenerator:
    def __init__(self, project_id, location="us-central1"):
        vertexai.init(project=project_id, location=location)
        self.model = GenerativeModel("gemini-1.5-flash")

    def generate_file(self, spec: dict, file_path: str, purpose: str):
        prompt = f"""
        Generate Flutter code for the file: {file_path}
        Purpose: {purpose}
        App Spec: {json.dumps(spec)}
        
        Use Riverpod for state management and Material 3.
        Return ONLY the file content.
        """
        response = self.model.generate_content(prompt)
        return response.text

    def repair_code(self, file_path: str, content: str, errors: list):
        prompt = f"""
        Repair the following Flutter code for file: {file_path}
        
        Errors discovered:
        {json.dumps(errors)}
        
        Original Code:
        ```dart
        {content}
        ```
        
        Return ONLY the corrected file content.
        """
        response = self.model.generate_content(prompt)
        return response.text
