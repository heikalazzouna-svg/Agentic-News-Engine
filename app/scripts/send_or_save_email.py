import os
from datetime import datetime
from dotenv import load_dotenv
from app.services.process_email import generate_email_digest
from app.services.email import digest_to_html

load_dotenv()

OUT_DIR = os.path.join(os.getcwd(), 'out')
os.makedirs(OUT_DIR, exist_ok=True)

try:
    digest = generate_email_digest(hours=24, top_n=10)
    md = digest.to_markdown()
    html = digest_to_html(digest)
    timestamp = datetime.now().strftime('%Y%m%dT%H%M%S')
    md_path = os.path.join(OUT_DIR, f'digest_{timestamp}.md')
    html_path = os.path.join(OUT_DIR, f'digest_{timestamp}.html')
    with open(md_path, 'w', encoding='utf-8') as f:
        f.write(md)
    with open(html_path, 'w', encoding='utf-8') as f:
        f.write(html)
    print('Digest generated and saved to:')
    print(' -', md_path)
    print(' -', html_path)

    # Attempt to send email if credentials are present
    MY_EMAIL = os.getenv('MY_EMAIL')
    APP_PASSWORD = os.getenv('APP_PASSWORD')
    if MY_EMAIL and APP_PASSWORD:
        from app.services.email import send_email
        subject = f"Daily AI News Digest - {digest.introduction.greeting.split('for ')[-1] if 'for ' in digest.introduction.greeting else 'Today'}"
        try:
            send_email(subject=subject, body_text=md, body_html=html)
            print('Email sent successfully to', MY_EMAIL)
        except Exception as e:
            print('Failed to send email:', e)
            print('Saved digest files above.')
    else:
        print('SMTP credentials not found; email not sent. Files saved.')
except Exception as e:
    print('Failed to generate email digest:', e)
    raise
