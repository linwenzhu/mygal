"""Deterministic stage model shared by validation, tracing and ATL generation."""

from dataclasses import dataclass, replace
from itertools import combinations

from PIL import Image

CANVAS = (1920, 1080)
SLOTS = {"left": .2, "center": .5, "right": .8}
# time, relative x/y offsets, scale, alpha. The ATL emitter uses these same samples.
IDLE = (0, 0, 1., 1.)
MOTIONS = {
    "enter_left": ((0., -100, 0, 1., 0.), (.42, *IDLE)),
    "enter_right": ((0., 100, 0, 1., 0.), (.42, *IDLE)),
    "fade_in": ((0., 0, 0, 1., 0.), (.32, *IDLE)),
    "fade_out": ((0., *IDLE), (.32, 0, 0, 1., 0.)),
    "close_up": ((0., *IDLE), (.26, 0, 0, 1.12, 1.), (.52, *IDLE)),
    "slow_zoom": ((0., *IDLE), (1.6, 0, 0, 1.05, 1.), (3.2, *IDLE)),
    "step_back": ((0., *IDLE), (.21, 0, 0, .88, 1.), (.42, *IDLE)),
    "shake": ((0., *IDLE), (.06, -8, 0, 1., 1.), (.12, 8, 0, 1., 1.), (.20, *IDLE)),
    "bounce": ((0., *IDLE), (.13, 0, -16, 1., 1.), (.32, *IDLE)),
}
ENTRANCES = {"enter_left", "enter_right", "fade_in"}


class StageError(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise StageError(message)


@dataclass(frozen=True)
class Sprite:
    size: tuple
    bbox: tuple

    @classmethod
    def read(cls, path):
        with Image.open(path) as image:
            bbox = image.convert("RGBA").getchannel("A").getbbox()
            require(bbox is not None, f"{path.name}: empty sprite alpha")
            return cls(image.size, bbox)


@dataclass(frozen=True)
class Actor:
    asset: str
    slot: str
    z: int
    expression: str | None = None

    def as_trace(self, sprite):
        return {
            "visible": True, "asset_id": self.asset, "expression": self.expression, "slot": self.slot,
            "bottom_anchor": 1.0, "scale": 1.0, "offset": [0, 0],
            "alpha": 1.0, "zorder": self.z, "layer": "master",
            "bounds": bounds(self, sprite),
        }


@dataclass
class Stage:
    actors: dict
    background: str | None = None
    music: str | None = None
    # SFX may still be playing across interactions. Track channels that have
    # been started since their last explicit synchronization.
    sounds: frozenset = frozenset()

    def copy(self):
        return replace(self, actors=self.actors.copy())

    def trace(self, sprites, cast):
        return {
            "background": self.background, "music": self.music, "sfx_channels": sorted(self.sounds),
            "characters": {
                cid: self.actors[cid].as_trace(sprites[self.actors[cid].asset])
                if cid in self.actors else {"visible": False}
                for cid in cast
            },
        }


def bounds(actor, sprite, pose=IDLE, *, xalign=None):
    width, height = CANVAS
    dx, dy, scale, _alpha = pose
    anchor = SLOTS[actor.slot] if xalign is None else xalign
    w, h = sprite.size
    # Ren'Py xalign applies to the available space after scaling the image.
    x, y = (width - w * scale) * anchor + dx, height - h * scale + dy
    l, t, r, b = sprite.bbox
    return x + l * scale, y + t * scale, x + r * scale, y + b * scale


def overlap(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def verify(stage, sprites, moving=None, poses=None, *, origin_slot=None):
    """Use a conservative swept alpha bounding box for an isolated action.

    At a fixed alignment, linear offset/scale makes each bound linear between
    keyframes. For a slot move, scale is fixed and only alignment interpolates.
    Z-order cannot make overlapping pixels safe.
    """
    rects = {}
    for cid, actor in stage.actors.items():
        sprite = sprites[actor.asset]
        if cid == moving and origin_slot:
            samples = [bounds(actor, sprite, xalign=SLOTS[slot]) for slot in (origin_slot, actor.slot)]
        else:
            samples = [bounds(actor, sprite, p[1:]) for p in poses] if cid == moving and poses else [
                bounds(actor, sprite)
            ]
        rect = tuple(fn(s[i] for s in samples) for i, fn in enumerate((min, min, max, max)))
        require(0 <= rect[0] < rect[2] <= CANVAS[0] and 0 <= rect[1] < rect[3] <= CANVAS[1],
                f"{cid}: visible alpha outside the canvas ({actor.slot})")
        rects[cid] = rect
    for a, b in combinations(stage.actors, 2):
        require(not (stage.actors[a].slot == stage.actors[b].slot == "center"), f"{a}/{b}: two center actors")
        require(not overlap(rects[a], rects[b]), f"{a}/{b}: visible alpha bounds overlap")
