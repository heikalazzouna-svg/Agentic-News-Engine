import os
from typing import List
import os
from typing import List
try:
    import google.genai as genai
except Exception:
    import google.generativeai as genai  # fallback
from pydantic import BaseModel, Field
from dotenv import load_dotenv
from .parse_utils import extract_json_from_text

load_dotenv()


class RankedArticle(BaseModel):
    digest_id: str = Field(description="The ID of the digest (article_type:article_id)")
    relevance_score: float = Field(description="Relevance score from 0.0 to 10.0", ge=0.0, le=10.0)
    rank: int = Field(description="Rank position (1 = most relevant)", ge=1)
    reasoning: str = Field(description="Brief explanation of why this article is ranked here")


class RankedDigestList(BaseModel):
    articles: List[RankedArticle] = Field(description="List of ranked articles")


CURATOR_PROMPT = """You are an expert AI news curator specializing in personalized content ranking for AI professionals.

Your role is to analyze and rank AI-related news articles, research papers, and video content based on a user's specific profile, interests, and background.

Ranking Criteria:
1. Relevance to user's stated interests and background
2. Technical depth and practical value
3. Novelty and significance of the content
4. Alignment with user's expertise level
5. Actionability and real-world applicability

Scoring Guidelines:
- 9.0-10.0: Highly relevant, directly aligns with user interests, significant value
- 7.0-8.9: Very relevant, strong alignment with interests, good value
- 5.0-6.9: Moderately relevant, some alignment, decent value
- 3.0-4.9: Somewhat relevant, limited alignment, lower value
- 0.0-2.9: Low relevance, minimal alignment, little value

Rank articles from most relevant (rank 1) to least relevant. Ensure each article has a unique rank."""


class CuratorAgent:
    def __init__(self, user_profile: dict):
        genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
        self.model = genai.GenerativeModel('gemini-2.0-flash')
        self.user_profile = user_profile
        self.system_prompt = self._build_system_prompt()

    def _build_system_prompt(self) -> str:
        interests = "\n".join(f"- {interest}" for interest in self.user_profile["interests"])
        preferences = self.user_profile["preferences"]
        pref_text = "\n".join(f"- {k}: {v}" for k, v in preferences.items())
        
        return f"""{CURATOR_PROMPT}

User Profile:
Name: {self.user_profile["name"]}
Background: {self.user_profile["background"]}
Expertise Level: {self.user_profile["expertise_level"]}

Interests:
{interests}

Preferences:
{pref_text}"""

    def rank_digests(self, digests: List[dict]) -> List[RankedArticle]:
        if not digests:
            return []
        
        digest_list = "\n\n".join([
            f"ID: {d['id']}\nTitle: {d['title']}\nSummary: {d['summary']}\nType: {d['article_type']}"
            for d in digests
        ])
        
        user_prompt = f"""Rank these {len(digests)} AI news digests based on the user profile:

{digest_list}

Provide a relevance score (0.0-10.0) and rank (1-{len(digests)}) for each article, ordered from most to least relevant.
Your response should be a JSON object that I can parse into a Pydantic model with the following structure:
{{
    "articles": [
        {{
            "digest_id": "...",
            "relevance_score": ...,
            "rank": ...,
            "reasoning": "..."
        }}
    ]
}}
"""

        try:
            response = self.model.generate_content(
                self.system_prompt + user_prompt,
                generation_config=genai.types.GenerationConfig(
                    candidate_count=1,
                    temperature=0.3,
                )
            )
            text = getattr(response, 'text', None) or str(response)
            ranked_list_data = extract_json_from_text(text)
            ranked_list = RankedDigestList(**ranked_list_data)
            return ranked_list.articles if ranked_list else []
        except Exception as e:
            print(f"Error ranking digests: {e}")
            # Fallback: rank by published_at (most recent first) and assign simple scores
            try:
                def parse_time(d):
                    t = d.get('published_at') or d.get('created_at')
                    if t is None:
                        return datetime.min
                    if hasattr(t, 'timestamp'):
                        return t
                    # attempt to parse string
                    from dateutil import parser
                    return parser.parse(t)

                sorted_d = sorted(digests, key=lambda x: parse_time(x), reverse=True)
                ranked = []
                for idx, d in enumerate(sorted_d, start=1):
                    score = max(0.0, 10.0 - (idx - 1) * 1.0)
                    ranked.append(RankedArticle(
                        digest_id=d['id'],
                        relevance_score=score,
                        rank=idx,
                        reasoning='Recent and likely relevant based on recency.'
                    ))
                return ranked
            except Exception as e2:
                print(f"Fallback ranking failed: {e2}")
                return []
