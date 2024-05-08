from ui_scorer.models.module_warning import ModuleWarning


class ModuleScore:
    name: str
    score: int = -1
    warnings: list[ModuleWarning] = []

    def __init__(
        self,
        name: str,
    ) -> None:
        self.name = name


if __name__ == "__main__":
    ms = ModuleScore("")
    print(ms.score)
    print(ms.warnings)
