from module_score import ModuleScore


class Module:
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
