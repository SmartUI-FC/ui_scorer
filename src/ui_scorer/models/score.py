from ui_scorer.models.module_score import ModuleScore


class Score:
    score: float = -1
    modular_scores: list[ModuleScore]

    def __init__(self):
        self.modular_scores = []


if __name__ == "__main__":
    s = Score()
    print(s.score)
    print(s.modular_scores)
