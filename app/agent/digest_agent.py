import os
from typing import Optional
try:
    import google.genai as genai
except Exception:
    import google.generativeai as genai  # fallback for older installs
from pydantic import BaseModel
from dotenv import load_dotenv
from .parse_utils import extract_json_from_text

load_dotenv()


class DigestOutput(BaseModel):
    title: str
    summary: str

PROMPT = """You are an expert AI news analyst specializing in summarizing technical articles, research papers, and video content about artificial intelligence.

Your role is to create concise, informative digests that help readers quickly understand the key points and significance of AI-related content.

Guidelines:
- Create a compelling title (5-10 words) that captures the essence of the content
- Write a 2-3 sentence summary that highlights the main points and why they matter
- Focus on actionable insights and implications
- Use clear, accessible language while maintaining technical accuracy
- Avoid marketing fluff - focus on substance
- Your response should be a JSON object that I can parse into a Pydantic model with the following structure:
{{
    "title": "...",
    "summary": "..."
}}
"""


class DigestAgent:
    def __init__(self):
        genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
        self.model = genai.GenerativeModel('gemini-2.0-flash')
        self.system_prompt = PROMPT

    def generate_digest(self, title: str, content: str, article_type: str) -> Optional[DigestOutput]:
        try:
            user_prompt = f"Create a digest for this {article_type}: \n Title: {title} \n Content: {content[:8000]}"

            response = self.model.generate_content(
                self.system_prompt + user_prompt,
                generation_config=genai.types.GenerationConfig(
                    candidate_count=1,
                    temperature=0.7,
                )
            )
            
            # Extract JSON robustly from the model response
            text = getattr(response, 'text', None) or str(response)
            try:
                parsed = extract_json_from_text(text)
                if isinstance(parsed, dict):
                    return DigestOutput(**parsed)
            except Exception as e:
                print(f"Response parsing failed: {e}")
                raise
        except Exception as e:
            print(f"Error generating digest: {e}")
            # Fallback: simple extractive summary if LLM unavailable
            try:
                sentences = [s.strip() for s in content.split('.') if s.strip()]
                summary_sentences = sentences[:2]
                summary = ('. '.join(summary_sentences) + '.') if summary_sentences else (content[:300] + ('...' if len(content) > 300 else ''))
                short_title = title if len(title.split()) <= 10 else ' '.join(title.split()[:8]) + '...'
                return DigestOutput(title=short_title, summary=summary)
            except Exception as e2:
                print(f"Fallback summarizer failed: {e2}")
                return None

