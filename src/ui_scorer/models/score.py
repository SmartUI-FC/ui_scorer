from models import ModuleScore


class Score:
    score: int = -1
    modular_scores: list[ModuleScore] = []


if __name__ == "__main__":
    s = Score()
    print(s.score)
    print(s.modular_scores)
