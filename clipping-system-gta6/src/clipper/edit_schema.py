import re
from typing import Annotated, Any, Literal, Self

from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    Field,
    SerializerFunctionWrapHandler,
    model_serializer,
    model_validator,
)

from clipper.vocab import (
    Animation,
    BrollLayout,
    CaptionPresetName,
    ClipType,
    Ease,
    Emotion,
    EndingType,
    LayoutName,
    MomentKind,
    MusicVolume,
    NoFaceFallback,
    NoiseReduction,
    OverlayPurpose,
    OverlayStyleName,
    Pace,
    PositionName,
    ProfileName,
    SfxCategory,
    SfxLevel,
    StrategyName,
    Transition,
    ZoomStrength,
)

ANCHOR_PATTERN = r"^(w_\d{6}(:end)?|t=\d+(\.\d+)?|@start|@end)$"
FORBIDDEN_TEXT = re.compile(r"[{}\\]|[\U0001F000-\U0001FAFF☀-➿️‍]")

Anchor = Annotated[str, Field(pattern=ANCHOR_PATTERN)]
WordId = Annotated[str, Field(pattern=r"^w_\d{6}$")]
Reason = Annotated[str, Field(min_length=1)]


def _plain_text(value: str) -> str:
    found = FORBIDDEN_TEXT.search(value)
    if found:
        raise ValueError(f"caractère interdit à l'écran : {found.group()!r} (pas d'emoji ni de balise ASS)")
    return value


ScreenText = Annotated[str, Field(min_length=1, max_length=160), AfterValidator(_plain_text)]
OptionalScreenText = Annotated[str, Field(max_length=160), AfterValidator(_plain_text)]


class _Strict(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class Moment(_Strict):
    at: Anchor
    kind: MomentKind
    note: Reason


class Analysis(_Strict):
    types: tuple[ClipType, ...] = Field(min_length=1, max_length=4)
    emotion: Emotion
    pace: Pace
    summary: Reason
    moments: tuple[Moment, ...] = ()


class StyleChoice(_Strict):
    strategy: StrategyName
    profile: ProfileName
    reason: Reason


class Span(_Strict):
    start: Anchor
    end: Anchor


class Teaser(_Strict):
    start: Anchor
    end: Anchor
    transition: Transition
    reason: Reason


class Ending(_Strict):
    type: EndingType
    duration_s: float = Field(ge=0, le=3)

    @model_validator(mode="after")
    def _duration_matches_type(self) -> Self:
        if self.type == "cut" and self.duration_s != 0:
            raise ValueError("duration_s doit valoir 0 pour une fin « cut »")
        if self.type != "cut" and self.duration_s <= 0:
            raise ValueError(f"duration_s doit être positif pour une fin « {self.type} »")
        return self


class Structure(_Strict):
    start: Anchor
    end: Anchor
    teaser: Teaser | None = None
    payoff: Span
    ending: Ending


class WordsCut(_Strict):
    type: Literal["words"]
    start: WordId
    end: WordId
    reason: Reason
    transition: Transition


class PauseCut(_Strict):
    type: Literal["pause"]
    after: WordId
    keep_s: float = Field(ge=0, le=1.5)
    reason: Reason
    transition: Transition


Cut = Annotated[WordsCut | PauseCut, Field(discriminator="type")]


class PauseRule(_Strict):
    tighten_over_s: float = Field(ge=0.2, le=5)
    keep_s: float = Field(ge=0, le=1.5)
    keep_after: tuple[WordId, ...] = ()
    reason: Reason


class Shot(_Strict):
    at: Anchor
    layout: LayoutName
    reason: Reason


class Reframe(_Strict):
    layout: LayoutName
    no_face: NoFaceFallback
    shots: tuple[Shot, ...] = ()


class Zoom(_Strict):
    at: Anchor
    until: Anchor | None = None
    strength: ZoomStrength
    ease: Ease
    reason: Reason


class CaptionHide(_Strict):
    start: WordId
    end: WordId
    reason: Reason


class Captions(_Strict):
    enabled: bool
    preset: CaptionPresetName
    position: PositionName
    emphasis: tuple[WordId, ...] = ()
    hide: tuple[CaptionHide, ...] = ()
    corrections: dict[WordId, ScreenText] = Field(default_factory=dict)
    tones: dict[WordId, Literal["green", "red", "none"]] = Field(default_factory=dict)


class TextOverlay(_Strict):
    text: ScreenText
    at: Anchor
    until: Anchor
    style: OverlayStyleName
    position: PositionName
    animation: Animation
    purpose: OverlayPurpose


class CardSource(_Strict):
    kind: Literal["card"]
    title: ScreenText
    subtitle: OptionalScreenText = ""


class AssetSource(_Strict):
    kind: Literal["asset"]
    asset: Annotated[str, Field(pattern=r"^[a-z0-9_\-]+$")]


class MissingSource(_Strict):
    kind: Literal["none"]


BrollSource = Annotated[CardSource | AssetSource | MissingSource, Field(discriminator="kind")]


class Broll(_Strict):
    """Un B-roll posé sur un passage. « paraphrase » déclare que le texte de la carte reformule la parole ;
    « allow_short » autorise une image fixe (carte comme photo) affichée moins de 1,5 s, avec justification."""
    at: Anchor
    until: Anchor
    reason: Reason
    suggestion: Reason
    source: BrollSource
    layout: BrollLayout
    paraphrase: bool = False
    allow_short: bool = False


class Sfx(_Strict):
    at: Anchor
    sound: SfxCategory
    variant: Annotated[str, Field(pattern=r"^[a-z0-9_\-]+$")] | None = None
    level: SfxLevel
    reason: Reason


class Motion(_Strict):
    """Une technique du catalogue (config/motions.yaml) posée sur un passage. `params` suit le gabarit de la motion ;
    une clé `at` à l'intérieur (ancre de mot) devient l'instant `at_s`, compté depuis le début de la motion. Les
    textes stricts des params (libellés, lignes…) doivent venir de la parole ; « paraphrase » déclare une
    reformulation volontaire."""
    type: Annotated[str, Field(pattern=r"^[a-z0-9_]+$")]
    at: Anchor
    until: Anchor
    beat: Annotated[str, Field(pattern=r"^[a-z_]+$")]
    params: dict[str, Any] = Field(default_factory=dict)
    sfx: Literal["auto", "on", "none"] = "auto"
    reason: Reason
    paraphrase: bool = False
    priority: int = Field(default=2, ge=1, le=3)
    confidence: float = Field(default=0.8, ge=0, le=1)


class Music(_Strict):
    enabled: bool
    track: Annotated[str, Field(pattern=r"^[a-z0-9_\-]+$")] | None = None
    volume: MusicVolume | None = None
    offset_s: float = Field(default=0, ge=0)
    ducking: bool | None = None
    fade_in_s: float = Field(default=0, ge=0, le=5)
    fade_out_s: float = Field(default=0, ge=0, le=5)
    reason: Reason

    @model_validator(mode="after")
    def _complete_when_enabled(self) -> Self:
        if self.enabled:
            missing = [name for name in ("track", "volume", "ducking") if getattr(self, name) is None]
            if missing:
                raise ValueError(f"musique activée : préciser {', '.join(missing)}")
        elif self.track is not None:
            raise ValueError("musique désactivée : ne pas donner de track")
        return self


class Audio(_Strict):
    noise_reduction: NoiseReduction
    normalize: bool


class Graphics(_Strict):
    progress_bar: bool


class Transformation(_Strict):
    original: Reason
    added_value: Reason


class ChatPick(_Strict):
    """Message du chat à afficher (profil GTA). Le texte n'est jamais écrit ici : il est relu dans chat.jsonl."""
    message_id: Annotated[str, Field(pattern=r"^c_\d{6}$")]
    highlight: bool = False
    reason: Reason


class ChatSection(_Strict):
    messages: tuple[ChatPick, ...] = Field(min_length=1, max_length=12)


class BlurZone(_Strict):
    """Zone de l'image source floutée sur tout le clip, avant la mise en page (profil GTA) : chat des spectateurs
    incrusté, texte offensant. En fractions de l'image source (x, y, largeur, hauteur)."""
    x: Annotated[float, Field(ge=0, lt=1)]
    y: Annotated[float, Field(ge=0, lt=1)]
    w: Annotated[float, Field(gt=0, le=1)]
    h: Annotated[float, Field(gt=0, le=1)]
    reason: Reason
    # blur : texte à rendre illisible (chat) ; mosaic : gros pixels qui effacent une forme (nudité, +18).
    style: Literal["blur", "mosaic"] = "blur"

    @model_validator(mode="after")
    def _inside(self) -> Self:
        if self.x + self.w > 1 + 1e-6 or self.y + self.h > 1 + 1e-6:
            raise ValueError("zone floutée hors de l'image (x + w et y + h doivent rester ≤ 1)")
        return self

    @model_serializer(mode="wrap")
    def _omit_default_style(self, handler: SerializerFunctionWrapHandler) -> dict[str, Any]:
        """Style par défaut absent : les plans écrits avant la mosaïque gardent la même empreinte (approbations)."""
        data = handler(self)
        if self.style == "blur":
            data.pop("style", None)
        return data


class EditPlan(_Strict):
    schema_version: Literal[1] = 1
    clip_id: Annotated[str, Field(pattern=r"^clip_\d{3}$")]
    analysis: Analysis
    style: StyleChoice
    structure: Structure
    cuts: tuple[Cut, ...] = ()
    pauses: PauseRule | None = None
    reframe: Reframe
    zooms: tuple[Zoom, ...] = ()
    captions: Captions
    text_overlays: tuple[TextOverlay, ...] = ()
    broll: tuple[Broll, ...] = ()
    motions: tuple[Motion, ...] = ()
    sfx: tuple[Sfx, ...] = ()
    music: Music
    audio: Audio
    graphics: Graphics
    transformation: Transformation
    chat: ChatSection | None = None
    blur: tuple[BlurZone, ...] = Field(default=(), max_length=4)

    @model_serializer(mode="wrap")
    def _omit_absent_chat(self, handler: SerializerFunctionWrapHandler) -> dict[str, Any]:
        """Sections GTA absentes : rien n'apparaît, les plans podcast restent identiques au caractère près."""
        data = handler(self)
        if self.chat is None:
            data.pop("chat", None)
        if not self.blur:
            data.pop("blur", None)
        return data


def edit_json_schema() -> dict[str, Any]:
    schema = EditPlan.model_json_schema()
    schema["$id"] = "clipper/edit.schema.json"
    schema["title"] = "Plan d'édition d'un clip (edit/clip_XXX.edit.json)"
    return schema
