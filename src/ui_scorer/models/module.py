from ui_scorer.models.module_score import ModuleScore


class Module:
    def __init__(
        self,
        _: str = None,  # api key
    ) -> None:
        return

    def score(
        self,
        _: str,  # image path
    ) -> ModuleScore:
        return ModuleScore()


if __name__ == "__main__":
    m = Module()
    ms = m.score("dummy/path")
    print(ms.score)
    print(ms.warnings)
