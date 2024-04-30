from ui_scorer.modules import VisualAlignmentScorer
from ui_scorer.models import Module, Score


class UIScorer:
    scorers: list[Module] = []

    def __init__(
        self,
        roboflow_api_key: str = None,
    ) -> None:
        self.scorers.append(VisualAlignmentScorer(roboflow_api_key))
        return

    def score(
        self,
        image: str,
    ) -> Score:
        score = Score()

        score.score = 0
        for scorer in self.scorers:
            modular_score = scorer.score(image)
            score.modular_scores.append(modular_score)
            score.score += modular_score.score
        score.score /= len(score.modular_scores)

        return score
