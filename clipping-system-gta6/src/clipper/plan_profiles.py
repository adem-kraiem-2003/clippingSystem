"""Profil d'un projet pour la validation du plan : podcast (défaut, inchangé) ou GTA6_LIVESTREAM.

Un projet devient GTA par `clipper gta use <projet>` (étape `gta6_livestream` dans project.json). Pour lui seulement :
- un clip sans parole est accepté (`min_words` de config/gta.yaml) ;
- les blocages GTA (`gta_plan.verify_gta_plan`) s'ajoutent aux contrôles existants, à `plan validate` comme à
  `plan approve`.
Les projets podcast gardent exactement les réglages et les contrôles de `pipeline.yaml`.
"""
from pathlib import Path

from clipper.config import PlanConfig, Settings
from clipper.project import Project

GTA_STAGE = "gta6_livestream"


def is_gta(project: Project) -> bool:
    return GTA_STAGE in project.stages


def config_dir_of(settings: Settings) -> Path:
    return settings.styles_path.parent


def plan_config_for(project: Project, settings: Settings) -> PlanConfig:
    if not is_gta(project):
        return settings.pipeline.plan
    from clipper.gta_config import load_gta_config

    selection = load_gta_config(config_dir_of(settings)).selection
    return settings.pipeline.plan.model_copy(update={"min_words": selection.min_words})


def profile_issues(project_dir: Path, project: Project, plan, settings: Settings) -> list:
    if not is_gta(project):
        return []
    from clipper.gta_config import load_gta_config
    from clipper.gta_plan import verify_gta_plan

    issues, _ = verify_gta_plan(project_dir, plan, load_gta_config(config_dir_of(settings)), config_dir_of(settings))
    return issues
