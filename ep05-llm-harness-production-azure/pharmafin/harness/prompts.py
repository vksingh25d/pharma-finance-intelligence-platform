from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from string import Template

import yaml


@dataclass(frozen=True)
class PromptTemplate:
    name: str
    version: str
    system: str
    user: str

    def render(self, **values: str) -> list[dict[str, str]]:
        return [
            {"role": "system", "content": Template(self.system).substitute(values)},
            {"role": "user", "content": Template(self.user).substitute(values)},
        ]


class PromptRegistry:
    """Versioned prompts stored as YAML files, e.g. prompts/finance_variance@v2.yaml."""

    def __init__(self, directory: str | Path):
        self._templates: dict[tuple[str, str], PromptTemplate] = {}
        for path in sorted(Path(directory).glob("*.yaml")):
            data = yaml.safe_load(path.read_text())
            tpl = PromptTemplate(data["name"], str(data["version"]), data["system"], data["user"])
            self._templates[(tpl.name, tpl.version)] = tpl

    def get(self, name: str, version: str | None = None) -> PromptTemplate:
        versions = sorted(v for (n, v) in self._templates if n == name)
        if not versions:
            raise KeyError(f"prompt '{name}' not registered")
        return self._templates[(name, version or versions[-1])]
