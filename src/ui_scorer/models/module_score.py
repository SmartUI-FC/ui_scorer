from ui_scorer.models.module_warning import ModuleWarning


class ModuleScore:
    name: str
    score: float = -1
    warnings: list[ModuleWarning]

    def __init__(
        self,
        name: str,
    ) -> None:
        self.name = name
        self.warnings = []


if __name__ == "__main__":
    ms = ModuleScore("")
    print(ms.score)
    print(ms.warnings)
