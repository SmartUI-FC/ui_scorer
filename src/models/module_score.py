class ModuleScore:
    score: int = -1
    warnings: list[Warning] = []


if __name__ == "__main__":
    ms = ModuleScore()
    print(ms.score)
    print(ms.warnings)
