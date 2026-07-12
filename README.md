# 🚀 Agentic News Engine

**Agentic News Engine** is a fully automated, AI-driven news curation pipeline built specifically for my personal research and interests. It autonomously pulls the latest updates from top AI sources, ranks them based on my preferences, and delivers a highly personalized daily email digest.

## ✨ Features

- **Automated Scraping:** Automatically pulls the latest content from YouTube channels, Google AI Blog, and Anthropic.
- **AI Summarization & Ranking:** Uses Google's **Gemini 2.0-flash** to summarize articles and rank them by relevance to my specific interests.
- **Rate-Limit Protection:** Built-in intelligent pauses to respect API free-tier constraints.
- **Serverless Automation:** Runs 100% for free in the cloud using **GitHub Actions** on a daily cron schedule.
- **Cloud Database:** Stores processed digests securely in a **Neon PostgreSQL** database.
- **Daily Email Digest:** Delivers a beautifully formatted, AI-curated newsletter straight to my inbox every morning.

## 🛠️ Tech Stack

- **Language:** Python 3.12+
- **AI Agent:** Google Gemini 2.0-flash (via `google-genai`)
- **Database:** PostgreSQL (hosted on [Neon.tech](https://neon.tech/))
- **Deployment:** GitHub Actions (CI/CD Cron Jobs)
- **Package Manager:** `uv`
- **Email:** smtplib (Gmail integration)

## ⚙️ How It Works

1. **GitHub Actions** wakes up automatically at 8:00 AM UTC every day.
2. The `main.py` script connects to the **Neon PostgreSQL** database to check what has already been processed.
3. The scrapers check for new videos/articles.
4. **Gemini 2.0-flash** processes new content, generating summaries and scoring each piece's relevance to the `user_profile`.
5. The system constructs a personalized greeting and compiles the top 10 articles into an HTML/Markdown email.
6. The email is sent to my inbox!

## 🚀 Setup & Installation (For Local Testing)

1. Clone the repository and install dependencies using `uv`:
   ```bash
   uv sync
   ```

2. Create a `.env` file in the root directory and add your credentials (use `app/example.env` as a template):
   ```env
   DATABASE_URL=postgresql://your_user:your_pass@your_host/your_db
   GOOGLE_API_KEY=your_gemini_api_key
   MY_EMAIL=your_gmail_address
   APP_PASSWORD=your_gmail_app_password
   ```

3. Initialize the database tables:
   ```bash
   uv run python app/database/create_tables.py
   ```

4. Run the pipeline manually:
   ```bash
   uv run python main.py
   ```

## ☁️ Cloud Deployment

This project is configured to run automatically via GitHub Actions.
To set this up on a fork:
1. Add the following secrets to your GitHub Repository (**Settings > Secrets and variables > Actions**):
   - `DATABASE_URL`
   - `GOOGLE_API_KEY`
   - `MY_EMAIL`
   - `APP_PASSWORD`
2. Enable the workflow in the **Actions** tab.
