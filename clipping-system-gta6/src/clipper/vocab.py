from typing import Literal

ClipType = Literal["talking_head", "podcast", "debate", "story", "educational", "funny", "controversial",
                   "emotional", "surprising", "reaction", "interview", "news", "tutorial", "listicle", "narrative"]
Emotion = Literal["excited", "funny", "tense", "sad", "inspiring", "calm", "shocked", "angry", "wholesome",
                  "neutral"]
Pace = Literal["slow", "medium", "fast"]
MomentKind = Literal["hook", "punchline", "claim", "question", "reaction", "topic_change", "visual_needed",
                     "reframe_needed", "payoff", "context"]

StrategyName = Literal["FAST_PACED", "CLEAN_PODCAST", "STORYTELLING", "DRAMATIC", "EDUCATIONAL", "MEME",
                       "MINIMAL", "HIGH_ENERGY", "GTA_RAW", "GTA_STANDARD", "GTA_ADVANCED"]
ProfileName = Literal["DEFAULT", "DRAMATIC", "EDUCATIONAL", "ENERGETIC", "DARK", "CLEAN"]
CaptionPresetName = Literal["bold_highlight", "clean", "karaoke", "kinetic", "minimal", "pop"]
OverlayStyleName = Literal["headline", "label", "context", "stat", "question", "bar", "title"]
OverlayPurpose = Literal["hook", "context", "stat", "question", "announcement", "emphasis", "payoff", "commentary"]
PositionName = Literal["top", "upper", "middle", "lower_middle", "bar_top", "box_lower", "band_bottom"]
Animation = Literal["pop", "fade", "none"]
TextCase = Literal["upper", "sentence", "as_is"]
Highlight = Literal["active_word", "emphasis_only", "none"]

LayoutName = Literal["track_face", "center", "fit_blur",
                     # Profil GTA6_LIVESTREAM seulement (deux régions : gameplay et facecam du live).
                     "gameplay_full", "gameplay_pip", "gameplay_facecam_stack", "reaction_stack"]
GTA_LAYOUTS = ("gameplay_full", "gameplay_pip", "gameplay_facecam_stack", "reaction_stack")
FACECAM_LAYOUTS = ("gameplay_pip", "gameplay_facecam_stack", "reaction_stack")
NoFaceFallback = Literal["hold", "center", "fit_blur"]
Transition = Literal["cut", "punch_in", "flash"]
ZoomStrength = Literal["subtle", "medium", "strong"]
Ease = Literal["smooth", "snap", "slow"]
EndingType = Literal["cut", "fade_out", "freeze"]
BrollLayout = Literal["full", "top_half", "overlay"]

SfxCategory = Literal["whoosh", "hit", "pop", "click", "riser", "impact", "transition", "notification", "comedy",
                      "ambience"]
SfxLevel = Literal["subtle", "normal", "strong"]
MusicVolume = Literal["low", "medium", "high"]
NoiseReduction = Literal["none", "light", "medium"]
License = Literal["original", "cc0", "public-domain", "cc-by", "licensed", "user-owned"]
