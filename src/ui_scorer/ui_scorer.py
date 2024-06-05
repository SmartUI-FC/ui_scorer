from ui_scorer.modules import VisualAlignmentScorer, ColorAnalysisScorer, FontAnalysisScorer
from ui_scorer.models import Module, Score


class UIScorer:
    scorers: list[Module] = []

    def __init__(
        self,
        api_keys: dict[str, str] = None,
    ) -> None:
        if api_keys is None:
            api_keys = {}
        
        self.scorers.append(
            VisualAlignmentScorer(api_keys.get("visual_alignment", None))
        )
        self.scorers.append(
            ColorAnalysisScorer()
        )
        self.scorers.append(
            FontAnalysisScorer()
        )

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
