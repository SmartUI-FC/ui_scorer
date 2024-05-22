from ui_scorer.models import Module, ModuleScore, ModuleWarning
from colorthief import ColorThief


class ColorAnalysisScorer(Module):
    def __init__(self) -> None:
        self.module_score = ModuleScore(self.__class__.__name__)
        self.pallete : list[list]
        return
    
    def score_contrast(self) -> float:

        return 0.5
    
    def score_color_difference(self) -> float:

        return 0.5

    def calculate_score(self, subscores : list[float]) -> None:
        #TODO: implement calculation
        self.module_score.score = 1
    
        return 
        
    def score(self, 
              image_path: str = None,
    ) -> ModuleScore:
        color_thief = ColorThief(image_path)
        dominant_color = color_thief.get_color(quality=1)
        self.pallete = list(color_thief.get_palette(color_count=6))
        print("Palette: ", self.pallete)

        subscores = []
        subscores.append(self.score_contrast)
        subscores.append(self.score_color_difference)

        self.calculate_score(subscores)

        return self.module_score