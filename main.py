import os
from dotenv import load_dotenv
from src.summarize import Summary
# RSS
import feedparser

# Date processing
from datetime import datetime

# Jinja
from jinja2 import Template

# Email
from smtplib import SMTP_SSL
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# Structs
from dataclasses import dataclass, asdict
from typing import List

load_dotenv()

with open('template.html.jinja','r') as f:
    template = Template(f.read())


@dataclass
class FeedEntryObject:
    title: str
    updated: str
    author: str
    summary: str
    body: str
    link: str


    def __post_init__(self):
        """__post_init__

        Munge some of the text back into the human realm.
        """
        
        self.title = self.title
        self.summary = self.summary 
        self.body = self.body

@dataclass
class FeedObject:
    source: str
    title: str
    entries: List[FeedEntryObject]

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
        
    msg = MIMEText(body)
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

def dump_template_out(feed_objects: List[FeedObject]) -> None:   
    
    print(template.render(feed_objects=[asdict(x) for x in feed_objects]))


def entry_builder(entry: str) -> FeedEntryObject:

    return FeedEntryObject(
        title=entry.title,
        updated=entry.updated if 'updated' in x else entry.published,
        author=entry.author if 'author' in x else '',
        summary=entry.summary if entry.summary != entry.content[0].value else Summary(
                text=entry.content[0].value, 
                length=2
            ).summarize(),
        body=entry.content[0].value,
        link=entry.link
    )

def qualify_feed(feed: str) -> bool:
    
    if 'published' in feed.keys():
        date_to_check = datetime(*feed.published_parsed)
    elif 'updated' in feed.keys():
        date_to_check = datetime(*feed.updated_parsed)
    else:
        return False
    
    date_shift = dateime.now(UTC) - timedelta(hours=25)

    if date_to_check < date_shift:
        return False
    else:
        return True

def qualify_entry(entry: str) -> bool:
    repsonse = False

    if 'sponsors' not in entry.id:
        response = True
    
    if response:
        if 'published' in entry.keys():
            date_to_check = datetime.fromisoformat(entry.published)
        elif 'updated' in entry.keys():
            date_to_check = datetime.fromisoformat(entry.updated)
        else:
            response = False
    
    if response:
        date_shift = datetime.now(UTC) - timedelta(hours=25)
        if date_to_check < date_shift:
            response = False

    return response

def feed_check(feed: str) -> bool:
    """feed_check
    I only support Atom feeds.
    * https://en.wikipedia.org/wiki/Atom_(web_standard)
    * https://www.ietf.org/rfc/rfc4287.txt
    """
    
    if not feed.bozo:
        if 'atom' in feed.version:
            return True
        else:
            return False
    else:
        return False

def main():

    sources=open('sources.txt','r').read().splitlines()

    feed_objects = []
    for source in sources:
        data = feedparser.parse(source)
        if feed_check(feed=data) and qualify_feed(feed=data):
            send_entries = [ x for x in entries if qualify_entry(x) ]
            feed_objects.append(FeedObject(
                source=data.feed.link,
                title=data.feed.title,
                entries=send_entries
            ))

    dump_template_out(feed_objects=feed_objects)

if __name__ == "__main__":
    main()
