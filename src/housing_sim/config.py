"""Load model assumptions from config/assumptions.yaml.

Keeping every assumption in one YAML file separates *what we assume* from
*how the model computes*. Nothing in model.py hard-codes a parameter value.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CONFIG = REPO_ROOT / "config" / "assumptions.yaml"


@dataclass(frozen=True)
class Parameter:
    """One uncertain assumption with a low / central / high range."""

    name: str
    label: str
    plain: str
    low: float
    central: float
    high: float
    unit: str
    applies_to: tuple[str, ...]
    source: str

    def __post_init__(self) -> None:
        if not (self.low <= self.central <= self.high):
            raise ValueError(
                f"Parameter '{self.name}': need low <= central <= high, got "
                f"{self.low}, {self.central}, {self.high}"
            )


@dataclass(frozen=True)
class Assumptions:
    """All assumptions the model needs."""

    horizon_years: int
    start_year: int
    monte_carlo_draws: int
    random_seed: int
    fee_per_unit: float
    fee_cut_share: float
    parameters: dict[str, Parameter] = field(default_factory=dict)

    def central_values(self) -> dict[str, float]:
        """Return {name: central value} for every parameter."""
        return {name: p.central for name, p in self.parameters.items()}


def load_assumptions(path: Path | str = DEFAULT_CONFIG) -> Assumptions:
    """Read and validate the assumptions file."""
    with open(path, encoding="utf-8") as fh:
        raw = yaml.safe_load(fh)  # safe_load: never executes YAML tags

    params = {}
    for name, spec in raw["parameters"].items():
        params[name] = Parameter(
            name=name,
            label=spec["label"],
            plain=" ".join(str(spec["plain"]).split()),
            low=float(spec["low"]),
            central=float(spec["central"]),
            high=float(spec["high"]),
            unit=spec["unit"],
            applies_to=tuple(spec["applies_to"]),
            source=" ".join(str(spec["source"]).split()),
        )

    fee = raw["fee_scenario"]
    return Assumptions(
        horizon_years=int(raw["horizon_years"]),
        start_year=int(raw["start_year"]),
        monte_carlo_draws=int(raw["monte_carlo_draws"]),
        random_seed=int(raw["random_seed"]),
        fee_per_unit=float(fee["fee_per_unit"]),
        fee_cut_share=float(fee["fee_cut_share"]),
        parameters=params,
    )
