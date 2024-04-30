from ui_scorer.models.module_warning import ModuleWarning


class ModuleScore:
    score: int = -1
    warnings: list[ModuleWarning] = []


if __name__ == "__main__":
    ms = ModuleScore()
    print(ms.score)
    print(ms.warnings)
