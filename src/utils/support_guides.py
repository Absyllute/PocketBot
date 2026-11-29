from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit

SITE = "https://pockethost.online"
# Topic, words in article URLs, and a landing page when no article matches.
TOPICS = {
    "Installation and setup": (("hardware", "setup", "install"), "/faq"),
    "Joining and crossplay": (("cross-platform", "crossplay", "connect"), "/faq"),
    "Lag and performance": (("optimization", "performance"), "/blog"),
    "Crashes and startup": (("startup", "crash"), "/faq"),
    "Plugins and mods": (("plugin", "mods"), "/blog"),
    "Worlds and backups": (("backup", "world"), "/faq"),
    "Account and Premium": (("premium", "account"), "/faq"),
    "Bug report": ((), "/faq"),
    "Player report or appeal": ((), None),
    "Other support": ((), "/faq"),
}


class ArticleIndex(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls = []

    def handle_starttag(self, tag, attrs):
        href = dict(attrs).get("href")
        if tag != "a" or not href:
            return
        url = urlsplit(urljoin(SITE + "/blog", href))
        if url.scheme == "https" and url.netloc == "pockethost.online" and url.path.startswith("/blog/"):
            link = SITE + url.path.rstrip("/")
            if link not in self.urls:
                self.urls.append(link)


def guide_for(topic, urls):
    keywords, fallback = TOPICS[topic]
    for keyword in keywords:
        for url in urls:
            if keyword in urlsplit(url).path.lower():
                return url
    return SITE + fallback if fallback else None
