from app.database.repository import Repository
import json

repo = Repository()

print("Connecting to DB and fetching samples...")

youtube_videos = repo.session.query(repo.session.query.__self__.__class__).all() if False else None
# Fetch first 5 from each table
from app.database.models import YouTubeVideo, GoogleAIArticle, AnthropicArticle, Digest

def serialize(obj):
    if obj is None:
        return None
    d = {}
    for col in obj.__table__.columns:
        val = getattr(obj, col.name)
        try:
            json.dumps(str(val))
            d[col.name] = str(val)
        except Exception:
            d[col.name] = repr(val)
    return d

print('\nYouTube Videos:')
videos = repo.session.query(YouTubeVideo).limit(5).all()
print('count:', repo.session.query(YouTubeVideo).count())
for v in videos:
    print(json.dumps(serialize(v), ensure_ascii=False))

print('\nGoogle AI Articles:')
articles = repo.session.query(GoogleAIArticle).limit(5).all()
print('count:', repo.session.query(GoogleAIArticle).count())
for a in articles:
    print(json.dumps(serialize(a), ensure_ascii=False))

print('\nAnthropic Articles:')
an_articles = repo.session.query(AnthropicArticle).limit(5).all()
print('count:', repo.session.query(AnthropicArticle).count())
for aa in an_articles:
    print(json.dumps(serialize(aa), ensure_ascii=False))

print('\nDigests:')
digests = repo.session.query(Digest).limit(5).all()
print('count:', repo.session.query(Digest).count())
for d in digests:
    print(json.dumps(serialize(d), ensure_ascii=False))

print('\nDone.')
