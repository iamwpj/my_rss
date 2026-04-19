# my_rss
A simple RSS checker to periodically find and send summaries to email. This will summarize using natural langauge (LSA, via [sumy](https://miso-belica.github.io/sumy/)) in case the publisher does not provide a summary or desciption of their post.

## Installation

1. Clone and configure with `uv`: `uv init`
2. Configure by copying `.env-sample` to `.env` and configuring values for the expected fields. Additional environment settings can be used (e.g., `HTTPS_PROXY`.)
3. Add any valid RSS Atom compatible feeds to a file called `sources.txt`.
4. Run: `uv run main.py`

## Timing

This is intended to run on a schedule, e.g. once per day. You can configure this `REFRESH_HOURS` in `.env`.

## Email formatting

You can customize the template, [`template.html.jinja`](./template.html.jinja). The current configuration will result in a simple, easy to read rendering with a summary and link to follow for each qualifying feed entry.

![Example email with basic formatting](./aux/email.png)