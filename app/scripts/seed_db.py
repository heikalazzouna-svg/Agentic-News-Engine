from datetime import datetime, timezone, timedelta
from app.database.repository import Repository

repo = Repository()
now = datetime.now(timezone.utc)

# Seed YouTube video with transcript
yt = repo.create_youtube_video(
    video_id="test123",
    title="Test AI Video: Gemini and Advances",
    url="https://youtube.com/watch?v=test123",
    channel_id="test-channel",
    published_at=now - timedelta(hours=1),
    description="A short test video about Gemini and AI advances.",
    transcript="This is a test transcript discussing Gemini, Google, and AI research advances. It's a synthesized example for testing digest generation."
)
print('YouTube seeded:', bool(yt))

# Seed Google AI article
ga = repo.create_google_ai_article(
    guid="ga-1",
    title="Google AI Blog: New Research on Gemini",
    url="https://ai.googleblog.com/sample-post",
    published_at=now - timedelta(hours=2),
    description="Google AI announces new findings related to multimodal models and Gemini."
)
print('Google AI article seeded:', bool(ga))

# Seed Anthropic article with markdown
an = repo.create_anthropic_article(
    guid="an-1",
    title="Anthropic Research Update",
    url="https://www.anthropic.com/blog/sample",
    published_at=now - timedelta(hours=3),
    description="Anthropic releases a brief research update.",
    category="research"
)
# Add markdown content
if an:
    repo.update_anthropic_article_markdown(guid=an.guid, markdown="# Anthropic Update\n\nThis is a sample markdown content about recent research updates.")
    print('Anthropic markdown updated')

print('Seeding complete.')
