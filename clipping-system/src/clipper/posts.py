from collections.abc import Sequence

from clipper.campaigns import PostRule
from clipper.render_models import RenderPlan

POSTS_FILE = "POSTS.md"
PLATFORM_LABELS = {"tiktok": "TikTok", "instagram": "Instagram Reels", "youtube": "YouTube Shorts"}


def hook_text(plan: RenderPlan) -> str:
    return next((" ".join(o.text.split()) for o in plan.overlays if o.purpose == "hook"), "")


def post_caption(plan: RenderPlan, mention: str) -> str:
    return f"{hook_text(plan)} {mention}".strip()


def post_lines(campaign: str, rule: PostRule, plans: Sequence[RenderPlan]) -> list[str]:
    lines = [f"# Publications : campagne {campaign}", "", f"Bio de chaque compte : {rule.bio}", "",
             "Chaque légende doit citer le compte principal ; le texte avant la mention peut être réécrit.", ""]
    for plan in plans:
        lines += [f"## {plan.clip_id} ({plan.timeline.duration:.1f} s)", ""]
        lines += [f"- {PLATFORM_LABELS[platform]} : {post_caption(plan, mention)}"
                  for platform, mention in rule.mentions.items()]
        lines.append("")
    return lines
