from .modules import VisualAlignmentScorer
from .models import Score


class UIScorer:
    scorers = []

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
        for scorer in self.scorers:
            score.modular_scores.append(scorer.score(image))

        return score
