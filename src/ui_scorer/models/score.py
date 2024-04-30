from ui_scorer.models.module_score import ModuleScore


class Score:
    score: int = -1
    modular_scores: list[ModuleScore] = []


if __name__ == "__main__":
    s = Score()
    print(s.score)
    print(s.modular_scores)
