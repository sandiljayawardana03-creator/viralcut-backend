import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()

class GeminiService:
    def __init__(self):
        genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
        self.model = genai.GenerativeModel('gemini-2.0-flash-exp')

    async def analyze_video(self, video_path: str):
        # Upload the video to Gemini
        video_file = genai.upload_file(path=video_path)
        
        prompt = """
        Analyze this video and identify the top 10 most viral, engaging, or high-energy segments.
        For each segment:
        1. Provide the 'start' time in seconds and 'duration' in seconds.
        2. Provide a 'Virality Score' out of 100.
        3. Provide a 'title' (catchy and clickbait).
        4. Provide a 'hook' (explanation of why it is viral).
        
        Format the output as a clean JSON list of objects like this: 
        [{"start": 10, "duration": 30, "score": 95, "title": "Example", "hook": "Example"}]
        """
        
        response = self.model.generate_content([video_file, prompt])
        return response.text
