from .bluesky import Bluesky
from .fediverse import Mastodon, Pixelfed
from .meta import Instagram, Threads
from .more import MANUAL, LinkedIn, Lemmy, Misskey, TikTok
from .peertube import PeerTube
from .others import X, Discord, Telegram

# Reihenfolge = Reihenfolge in der Oberfläche: offene Plattformen zuerst, dann kommerzielle, dann „von Hand“
REGISTRY = {p.id: p for p in [Mastodon(), Bluesky(), Lemmy(), PeerTube(), Pixelfed(), Misskey(), Threads(), Instagram(),
                               LinkedIn(), TikTok(), Telegram(), Discord(), X(), *MANUAL]}
