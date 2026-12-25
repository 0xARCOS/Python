"""Ejecuta el battle() original con cada combinación y guarda su texto."""

import contextlib
import io
import itertools
import json
import sys
from pathlib import Path
from typing import Callable

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "pm07"))

from ex0 import AquaFactory, FlameFactory  # noqa: E402
from ex1 import (HealingCreatureFactory,  # noqa: E402
                 TransformCreatureFactory)
from ex0.creature import CreatureFactory  # noqa: E402
from ex2 import (AggressiveStrategy, DefensiveStrategy,  # noqa: E402
                 NormalStrategy)
from ex2.base_strategy import BattleStrategy  # noqa: E402
from tournament import battle  # noqa: E402

FACTORIES: dict[str, Callable[[], CreatureFactory]] = {
    "flame": FlameFactory, "aqua": AquaFactory,
    "sprout": HealingCreatureFactory, "shift": TransformCreatureFactory}
STRATEGIES: dict[str, Callable[[], BattleStrategy]] = {
    "n": NormalStrategy, "d": DefensiveStrategy, "a": AggressiveStrategy}


def main() -> None:
    """Combate cada pareja de criatura y estrategia contra todas las demás."""
    fighters = list(itertools.product(FACTORIES, STRATEGIES))
    result = {}
    for one, two in itertools.product(fighters, repeat=2):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            battle([(FACTORIES[kind](), STRATEGIES[plan]())
                    for kind, plan in (one, two)])
        lines = out.getvalue().splitlines()
        lines = [" ".join(x.split()) for x in lines]
        fight = lines[lines.index("now fight!") + 1:]
        result["-".join((*one, *two))] = fight
    (HERE / "battles.json").write_text(json.dumps(result), encoding="utf-8")
    print(f"{len(result)} combates")


if __name__ == "__main__":
    main()
