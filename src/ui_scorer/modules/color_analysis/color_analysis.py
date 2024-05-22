from ui_scorer.models import Module, ModuleScore, ModuleWarning


class ColorAnalysisScorer(Module):
    def __init__(self) -> None:
        return

    def calculate_score(self) -> ModuleScore:
        #TODO: implement calculation
        score = ModuleScore(self.__class__.__name__)
        score.score = 1
        
        return score
    
    def score(self, 
              image_path: str = None,
    ) -> ModuleScore:
            


        score = self.calculate_score()
        return score