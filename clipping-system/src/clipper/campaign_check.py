import re
from collections.abc import Sequence
from pathlib import Path
from typing import NamedTuple

from clipper.campaigns import Campaign, WatermarkRule
from clipper.config import Settings
from clipper.edit_schema import EditPlan
from clipper.project import PROJECT_FILE, Project, ProjectError, load_project
from clipper.render_models import CaptionSpec, OverlaySpec, WatermarkSpec
from clipper.styles import Styles
from clipper.timeline import MappedWord
from clipper.watermark import WatermarkError, resolve_watermark

EPSILON = 1e-6
WORD_CHARS = re.compile(r"[^a-z0-9'*]")
POSSESSIVE = re.compile(r"'s?$")


class CampaignContext(NamedTuple):
    name: str
    campaign: Campaign
    source_title: str
    rights: str
    assets_dir: Path
    source_credit: str = ""


class Verdict(NamedTuple):
    watermark: WatermarkSpec | None
    errors: list[str]
    warnings: list[str]


def project_context(name: str, campaign: Campaign, project: Project, assets_dir: Path) -> CampaignContext:
    credit = " ".join(filter(None, (project.source.channel, project.source.uploader)))
    return CampaignContext(name, campaign, project.source.title, project.rights.status, assets_dir, credit)


def campaign_context(project_dir: Path, settings: Settings) -> CampaignContext | None:
    if not (project_dir / PROJECT_FILE).is_file():
        return None
    project = load_project(project_dir)
    if project.campaign is None:
        return None
    campaign = settings.campaigns.get(project.campaign)
    if campaign is None:
        raise ProjectError(f"campagne inconnue : {project.campaign} (campagnes définies : "
                           f"{', '.join(settings.campaigns)})")
    return project_context(project.campaign, campaign, project, settings.hardware.paths.assets_dir)


def _plain(text: str) -> str:
    return POSSESSIVE.sub("", WORD_CHARS.sub("", text.lower()))


def _matches(patterns: Sequence[str], word: str) -> bool:
    return any(re.fullmatch(pattern, word) for pattern in patterns)


def source_problems(context: CampaignContext) -> list[str]:
    campaign = context.campaign
    origin = f"{context.source_title} {context.source_credit}".lower()
    problems = []
    if not any(allowed.lower() in origin for allowed in campaign.allowed_sources):
        credit = f", chaîne {context.source_credit}" if context.source_credit else ""
        problems.append(f"source hors campagne : « {context.source_title} »{credit} (sources autorisées : "
                        f"{', '.join(campaign.allowed_sources)})")
    if context.rights not in campaign.allowed_rights:
        problems.append(f"droits « {context.rights} » : la campagne demande {', '.join(campaign.allowed_rights)}")
    return problems


def _edit_problems(campaign: Campaign, plan: EditPlan) -> list[str]:
    problems = []
    if plan.music.enabled and not campaign.audio.allow_music:
        problems.append("musique interdite (audio du podcast seul)")
    if plan.sfx and not campaign.audio.allow_sfx:
        problems.append("effets sonores interdits (audio du podcast seul)")
    if plan.broll and not campaign.allow_broll:
        problems.append("B-roll interdit par la campagne")
    if not plan.captions.enabled:
        problems.append("sous-titres obligatoires (incrustés, mot par mot)")
    elif plan.captions.preset not in campaign.caption_presets:
        problems.append(f"sous-titres « {plan.captions.preset} » : la campagne demande "
                        f"{' ou '.join(campaign.caption_presets)}")
    return problems


def _duration_problems(campaign: Campaign, duration: float) -> tuple[list[str], list[str]]:
    rule = campaign.duration
    if not rule.min_s <= duration <= rule.max_s:
        return [f"durée {duration:.1f} s hors des {rule.min_s:g} à {rule.max_s:g} s autorisés"], []
    if not rule.aim_min_s <= duration <= rule.aim_max_s:
        return [], [f"durée {duration:.1f} s : la campagne recommande {rule.aim_min_s:g} à {rule.aim_max_s:g} s"]
    return [], []


def _hook_problems(campaign: Campaign, overlays: Sequence[OverlaySpec]) -> list[str]:
    rule = campaign.hook
    if rule is None:
        return []
    hooks = [o for o in overlays if o.purpose == "hook"]
    if any(o.start <= rule.max_start_s + EPSILON and o.end - o.start >= rule.min_visible_s - EPSILON for o in hooks):
        return []
    return [f"accroche absente : un texte « hook » doit apparaître dans les {rule.max_start_s:g} premières secondes "
            f"et rester au moins {rule.min_visible_s:g} s"]


def subject_problems(campaign: Campaign, share: float | None) -> tuple[list[str], list[str]]:
    rule = campaign.subject
    if rule is None:
        return [], []
    if share is None:
        return ["le visage doit rester à l'écran, mais sa présence ne peut pas être mesurée sans le suivi du visage "
                "(lancer `clipper edit prepare`)"], []
    if share < rule.min_share - EPSILON:
        return [f"visage à l'écran {share:.0%} du temps : la campagne en demande au moins {rule.min_share:.0%} "
                "(plans sans visage, B-roll ou carte plein écran)"], []
    if share < rule.min_share + rule.warn_margin:
        return [], [f"visage à l'écran {share:.0%} du temps, tout près du minimum de {rule.min_share:.0%} : "
                    "la mesure est une estimation"]
    return [], []


def _covered_positions(rule: WatermarkRule, styles: Styles, overlays: Sequence[OverlaySpec], captions: CaptionSpec,
                       watermark: WatermarkSpec) -> list[str]:
    half = rule.text_band_half
    used = {o.position: "texte" for o in overlays}
    if captions.enabled:
        used[captions.position] = "sous-titres"
    problems = []
    for position, what in used.items():
        centre = styles.identity.positions[position]
        if centre - half < watermark.bottom and centre + half > watermark.top:
            problems.append(f"{what} en position « {position} » : la bande de texte recouvrirait le filigrane")
    return problems


def _word_problems(campaign: Campaign, mapped: Sequence[MappedWord], captions: CaptionSpec,
                   overlays: Sequence[OverlaySpec]) -> tuple[list[str], list[str]]:
    masked, blocked = campaign.words.masked, campaign.words.blocked
    errors, warnings = [], []
    shown = [(w.text, w.start) for e in captions.events for w in e.words] + [(o.text, o.start) for o in overlays]
    for text, start in shown:
        for word in text.split():
            plain = _plain(word)
            if "*" in word:
                continue
            if _matches(blocked, plain) or _matches(masked, plain):
                errors.append(f"mot « {word} » affiché à {start:.1f} s : propos interdit ou gros mot non masqué "
                              "(masquer avec captions.corrections, par exemple « f*** »)")
    for word in mapped:
        plain = _plain(word.text)
        if _matches(blocked, plain):
            errors.append(f"mot interdit prononcé à {word.start:.1f} s ({word.id}) : couper ce passage")
        elif _matches(masked, plain):
            warnings.append(f"gros mot prononcé à {word.start:.1f} s ({word.id}, « {word.text.strip()} ») : "
                            "audible même si masqué à l'écran")
    return sorted(set(errors)), warnings


def _watermark_verdict(context: CampaignContext, styles: Styles, overlays: Sequence[OverlaySpec],
                       captions: CaptionSpec) -> Verdict:
    rule = context.campaign.watermark
    if rule is None:
        return Verdict(None, [], [])
    try:
        resolution = resolve_watermark(context.assets_dir, rule)
    except WatermarkError as exc:
        return Verdict(None, [str(exc)], [])
    spec = resolution.spec
    errors = [*resolution.errors, *_covered_positions(rule, styles, overlays, captions, spec)]
    warnings = list(resolution.warnings)
    if spec.origin != "official":
        warnings.append("filigrane de substitution : acceptable pour un aperçu, le rendu final sera refusé "
                        "tant que le fichier officiel n'est pas installé")
    return Verdict(spec, errors, warnings)


def check_campaign(context: CampaignContext, plan: EditPlan, duration: float, mapped: Sequence[MappedWord],
                   captions: CaptionSpec, overlays: Sequence[OverlaySpec], styles: Styles,
                   subject_share: float | None = None) -> Verdict:
    campaign = context.campaign
    errors = [*source_problems(context), *_edit_problems(campaign, plan)]
    duration_errors, warnings = _duration_problems(campaign, duration)
    errors += [*duration_errors, *_hook_problems(campaign, overlays)]
    word_errors, word_warnings = _word_problems(campaign, mapped, captions, overlays)
    subject_errors, subject_warnings = subject_problems(campaign, subject_share)
    mark = _watermark_verdict(context, styles, overlays, captions)
    errors += [*word_errors, *subject_errors, *mark.errors]
    warnings += [*word_warnings, *subject_warnings, *mark.warnings]
    return Verdict(mark.watermark, [f"campagne {context.name} : {e}" for e in errors],
                   [f"campagne {context.name} : {w}" for w in warnings])
