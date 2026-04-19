# Supporting classes and functions
from src.summarize import Summary
from src.output import send_mail, dump_html

# RSS
import feedparser
from feedparser import FeedParserDict

# Date processing
from datetime import UTC, datetime, timedelta

# Structs
from dataclasses import dataclass
from typing import List

# Config
import dotenv
import os

dotenv.load_dotenv()

@dataclass
class FeedEntryObject:
    title: str
    updated: str
    author: str
    summary: str
    link: str


@dataclass
class FeedObject:
    source: str
    title: str
    entries: List[FeedEntryObject]


def summary_builder(entry: FeedParserDict.entries) -> str:  # type: ignore
    if entry.summary != entry.content[0].value:
        return entry.summary
    else:
        return Summary(text=entry.content[0].value, length=2).summarize()


def entry_builder(entry: FeedParserDict.entries) -> FeedEntryObject:  # type: ignore
    return FeedEntryObject(
        title=entry.title,
        updated=entry.updated if "updated" in entry else entry.published,
        author=entry.author if "author" in entry else "",
        summary=summary_builder(entry),
        link=entry.link,
    )


def qualify_feed(feed: FeedParserDict) -> bool:

    if "published_parsed" in feed.keys():
        date_to_check = datetime(*feed.published_parsed[:7]).replace(tzinfo=UTC)  # type: ignore
    elif "updated_parsed" in feed.keys():
        date_to_check = datetime(*feed.updated_parsed[:7]).replace(tzinfo=UTC)  # type: ignore
    else:
        print("Feed does not qualify based on update/published date")
        return False

    date_shift = datetime.now(tz=UTC) - timedelta(hours=int(os.environ['REFRESH_HOURS']))  # type: ignore

    if date_to_check < date_shift:
        return False
    else:
        return True


def qualify_entry(entry: FeedParserDict.entry) -> bool:  # type: ignore
    if "sponsors" not in entry.id:
        if "published_parsed" in entry.keys():
            date_to_check = datetime(*entry.published_parsed[:7]).replace(tzinfo=UTC)
        elif "updated_parsed" in entry.keys():
            date_to_check = datetime(*entry.updated_parsed[:7]).replace(tzinfo=UTC)
        else:
            return False

        date_shift = datetime.now(tz=UTC) - timedelta(hours=int(os.environ['REFRESH_HOURS']))  # type: ignore
        if date_to_check < date_shift:
            return False
        else:
            return True

    else:
        return False


def feed_check(feed: FeedParserDict) -> bool:
    """feed_check
    I only support Atom feeds.
    * https://en.wikipedia.org/wiki/Atom_(web_standard)
    * https://www.ietf.org/rfc/rfc4287.txt
    """

    if not feed.bozo:
        if "atom" in feed.version:
            return True
        else:
            return False
    else:
        return False


def main():

    sources = open("sources.txt", "r").read().splitlines()

    feed_objects = []
    for source in sources:
        data = feedparser.parse(source)
        if feed_check(feed=data):
            send_entries = [entry_builder(x) for x in data.entries if qualify_entry(x)]
            if len(send_entries) > 0:
                feed_objects.append(
                    FeedObject(
                        source=data.feed.link,  # type: ignore
                        title=data.feed.title,  # type: ignore
                        entries=send_entries,  # type: ignore
                    )
                )

    send_mail(
        body=dump_html(feed_objects=feed_objects), #type: ignore
        subject="Feed Updates"
    )


if __name__ == "__main__":
    main()
