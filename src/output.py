import os
import json
from datetime import datetime
from smtplib import SMTP_SSL
from email.mime.text import MIMEText
from dataclasses import asdict
from jinja2 import Template
from typing import List, Optional
import dotenv

dotenv.load_dotenv()

def send_mail(body: str, subject: str) -> dict:
    """send_email
    Not flexible. Configured for GMail, although
    I suspect it would work just fine for a local
    mail server too.
    Returns a dict:
        * Empty for success
        * Otherwise an entry with error for each rejected recipient.
    """

    sending_server = os.environ['MAIL_SENDING_SERVER']
        
    msg = MIMEText(body, 'html')
    msg['Subject'] = subject
    msg['From'] = os.environ['SEND_FROM']
    msg['To'] = os.environ['SEND_TO']

    with SMTP_SSL(
            host=sending_server,
            port=465
    ) as smtp_server:
        smtp_server.login(
            user=msg['From'],
            password=os.environ['GMAIL_APP_PASS']
        )
        result = smtp_server.sendmail(
            from_addr=msg['From'],
            to_addrs=msg['To'],
            msg=msg.as_string()
        )

    return result


def dump_html(feed_objects: List, output_file: Optional[str] = None) -> Optional[str]:
    """Dump feed objects as HTML using Jinja template.

    If output_file is provided, write the rendered HTML to that file.
    If output_file is None, return the rendered HTML string instead.
    """
    with open('template.html.jinja', 'r') as f:
        template = Template(f.read())

    html = template.render(
        feed_objects=[asdict(x) for x in feed_objects],
        render_date=datetime.now().strftime('%B %d, %Y'),
    )

    if output_file:
        with open(output_file, 'w+') as f:
            f.write(html)
        return None

    return html


def dump_json(feed_objects: List, output_file: str = 'output.json') -> None:
    """Dump feed objects as JSON to a file."""
    
    data = [asdict(x) for x in feed_objects]
    
    with open(output_file, 'w') as f:
        json.dump(data, f, indent=2)
