"""Module gta_moment_intelligence : repère, classe, ordonne et explique les moments de gameplay d'un live GTA 6.

Renseignement de gameplay seulement, à partir de l'image et du son du jeu : il ne lit ni la transcription ni le chat,
n'appelle aucun autre agent et ne décide jamais de publier (le GTA Strategist décide). Conception :
docs/gta6_livestream/MODULE_GTA_MOMENT_INTELLIGENCE.md.
"""
from clipper.gta_moment_intelligence.assessor import ClaudeSkillAssessor, FakeAssessor, VisualAssessor
from clipper.gta_moment_intelligence.contracts import GtaMoment, MomentSet
from clipper.gta_moment_intelligence.pipeline import analyze_moments

__all__ = ["ClaudeSkillAssessor", "FakeAssessor", "GtaMoment", "MomentSet", "VisualAssessor", "analyze_moments"]
