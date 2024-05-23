from ui_scorer.models import Module, ModuleScore, ModuleWarning
from colorthief import ColorThief
from colormath.color_objects import sRGBColor, LabColor
from colormath.color_conversions import convert_color
from colormath import color_diff_matrix
import numpy as np

class ColorAnalysisScorer(Module):
    def __init__(self) -> None:
        self.module_score = ModuleScore(self.__class__.__name__)
        self.pallete : list[list]
        return
    
    # COLOR COMPATIBILITY SCORING
    def get_lab_colors(self) -> tuple[list, list]:
        vectors = []
        matrices = []

        for color in self.pallete:
            color_srgb = sRGBColor(color[0], color[1], color[2], is_upscaled=True)
            color_lab = convert_color(color_srgb, LabColor)
            vectors.append(np.array([color_lab.lab_l, color_lab.lab_a, color_lab.lab_b]))
            matrices.append(np.array([(color_lab.lab_l, color_lab.lab_a, color_lab.lab_b)]))

        return vectors, matrices
    
    def score_color_compatibility(self) -> float:
        
        vectors, matrices = self.get_lab_colors()
        deltas = []

        # Calculate color differences between the pallet
        for i in range(len(self.pallete)):
            for j in range(i + 1, len(self.pallete)):
                        delta_e = color_diff_matrix.delta_e_cie2000(vectors[i], matrices[j])
                        delta_e = delta_e.item()
                        deltas.append(delta_e)
                        print("Color difference (Delta E):", delta_e)

        delta_sum = 0
        for i in range(len(deltas)):
             delta_sum += deltas[i]

        return delta_sum / len(deltas) / 50.0
    

    # COLOR CONTRAST SCORING
    def score_color_contrast(self) -> float:

        return 0.5


    def calculate_score(self, subscores : list[float]) -> None:
        #TODO: implement calculation
        brute_score = 0.0
        for i in range(len(subscores)):
            brute_score += subscores[i]

        self.module_score.score = brute_score / len(subscores)
    
        return 
        

    def score(self, 
              image_path: str = None,
    ) -> ModuleScore:
        color_thief = ColorThief(image_path)
        dominant_color = color_thief.get_color(quality=1)
        self.pallete = list(color_thief.get_palette(color_count=6))
        print("Palette: ", self.pallete)

        subscores = []
        subscores.append(self.score_color_compatibility())
        # subscores.append(self.score_color_contrast())
        self.calculate_score(subscores)

        return self.module_score