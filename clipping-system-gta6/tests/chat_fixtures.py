"""Fixtures de chat synthétiques, au format des vraies sources (replay YouTube de yt-dlp, commentaires Twitch)."""
import json
from pathlib import Path

from clipper.chat_models import ChatMessage

TEXT = "liveChatTextMessageRenderer"
PAID = "liveChatPaidMessageRenderer"
MEMBERSHIP = "liveChatMembershipItemRenderer"


def text_run(text: str) -> dict:
    return {"text": text}


def emoji_run(emoji_id: str, shortcut: str, custom: bool = False) -> dict:
    return {"emoji": {"emojiId": emoji_id, "shortcuts": [shortcut], "searchTerms": [shortcut.strip(":")],
                      "image": {"thumbnails": [{"url": "https://example.invalid/e.png"}]}, "isCustomEmoji": custom}}


def youtube_line(offset_ms: int, name: str, channel: str, runs: list[dict] | None, renderer: str = TEXT,
                 message_id: str | None = None) -> str:
    body: dict = {"authorName": {"simpleText": name}, "authorExternalChannelId": channel,
                  "id": message_id or f"id-{offset_ms}-{channel}", "timestampUsec": "1731000000000000",
                  "authorPhoto": {"thumbnails": []}}
    if runs is not None:
        body["message"] = {"runs": runs}
    action = {"clickTrackingParams": "x", "addChatItemAction": {"item": {renderer: body}, "clientId": "c"}}
    return json.dumps({"clickTrackingParams": "x", "replayChatItemAction": {
        "actions": [action], "videoOffsetTimeMsec": str(offset_ms)}, "isLive": True}, ensure_ascii=False)


def ticker_line(offset_ms: int) -> str:
    return json.dumps({"replayChatItemAction": {"actions": [{"addLiveChatTickerItemAction": {"item": {}}}],
                                                "videoOffsetTimeMsec": str(offset_ms)}})


def write_youtube(path: Path, lines: list[str]) -> Path:
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def twitch_comment(offset: str, name: str, user_id: str, body: str | None, fragments: list[dict] | None = None,
                   comment_id: str | None = None) -> str:
    message: dict = {"fragments": fragments or [{"text": body or "", "emoticon": None}], "user_badges": []}
    if body is not None:
        message["body"] = body
    commenter = {"display_name": name, "_id": user_id, "name": name.lower()}
    payload = {"_id": comment_id or f"tw-{offset}-{user_id}", "content_offset_seconds": "__OFFSET__",
               "commenter": commenter, "message": message}
    return json.dumps(payload, ensure_ascii=False).replace('"__OFFSET__"', offset)


def write_twitch(path: Path, comments: list[str]) -> Path:
    path.write_text('{"streamer": {"name": "demo"}, "comments": [' + ", ".join(comments) + "]}", encoding="utf-8")
    return path


def message(number: int, t: float, author: int, text: str) -> ChatMessage:
    return ChatMessage(id=f"c_{number:06d}", t=t, t_precision_s=0.001, author=f"viewer_{author:010x}", text=text,
                       platform="youtube")


class Builder:
    """Construit une liste de ChatMessage avec des identifiants dans l'ordre."""

    def __init__(self) -> None:
        self.messages: list[ChatMessage] = []

    def add(self, t: float, author: int, text: str) -> ChatMessage:
        item = message(len(self.messages) + 1, t, author, text)
        self.messages.append(item)
        return item

    def background(self, start: float, end: float, every: float = 10.0, authors: int = 3) -> None:
        t, n = start, 0
        while t < end:
            self.add(t, 900 + n % authors, "just chatting here")
            t, n = t + every, n + 1

    def sorted(self) -> list[ChatMessage]:
        ordered = sorted(self.messages, key=lambda m: m.t)
        return [m.model_copy(update={"id": f"c_{i:06d}"}) for i, m in enumerate(ordered, start=1)]
