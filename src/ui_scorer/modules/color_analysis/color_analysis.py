from ui_scorer.models import Module, ModuleScore, ModuleWarning
from colorthief import ColorThief
from colormath.color_objects import sRGBColor, LabColor, HSVColor
from colormath.color_conversions import convert_color
from colormath import color_diff_matrix
import numpy as np

class ColorAnalysisWarning(ModuleWarning):
    colors_suggested: list[tuple[int, int, int]] = []

class ColorAnalysisScorer(Module):
    def __init__(self) -> None:
        self.module_score = ModuleScore(self.__class__.__name__)
        self.palette: list[list]
        self.suggested_colors: list[tuple[int, int, int]] = []
        return
    
    # COLOR COMPATIBILITY SCORING
    def get_lab_colors(self) -> tuple[list, list]:
        vectors = []
        matrices = []

        for color in self.palette:
            color_srgb = sRGBColor(color[0], color[1], color[2], is_upscaled=True)
            color_lab = convert_color(color_srgb, LabColor)
            vectors.append(np.array([color_lab.lab_l, color_lab.lab_a, color_lab.lab_b]))
            matrices.append(np.array([(color_lab.lab_l, color_lab.lab_a, color_lab.lab_b)]))

        return vectors, matrices
    
    def score_color_compatibility(self) -> float:
        
        vectors, matrices = self.get_lab_colors()
        deltas = []

        # Calculate color differences between the pallet
        for i in range(len(self.palette)):
            for j in range(i + 1, len(self.palette)):
                        delta_e = color_diff_matrix.delta_e_cie2000(vectors[i], matrices[j])
                        delta_e = delta_e.item()
                        deltas.append(delta_e)

        delta_sum = 0
        for i in range(len(deltas)):
             delta_sum += deltas[i]
        
        score = delta_sum / len(deltas) / 50.0

        print("Compatibility ", score)

        if score < 0.6:
            warning = ColorAnalysisWarning()
            warning.description = (
                 f"The colors used in this website are not very compatible or are very similar, which may lead to users finding it odd looking"
            )
            self.module_score.warnings.append(warning)

        return score
    

    # COLOR HARMONY SCORING
    def rgb_to_hsv(self, rgb):
        color = sRGBColor(rgb[0], rgb[1], rgb[2])
        hsv = convert_color(color, HSVColor)
        return np.array([hsv.hsv_h, hsv.hsv_s, hsv.hsv_v])

    def calculate_complementary_score(self, hsv_colors):
        base_hue = hsv_colors[0][0]
        total_score = 0
        num_comparisons = 0

        for hsv in hsv_colors[1:]:
            hue_diff = abs(hsv[0] - base_hue)
            if hue_diff > 180:
                hue_diff = 180 - (hue_diff - 180)
            print("difference ", hue_diff, base_hue)
            total_score += hue_diff
            num_comparisons += 1

        average = total_score / num_comparisons
        print("average", average)
        normalized_score = average / 180
        print("normalized", normalized_score)
        return normalized_score

    def calculate_analogous_score(self, hsv_colors):
        base_hue = hsv_colors[0][0]
        total_score = 0
        num_comparisons = 0

        for hsv in hsv_colors[1:]:
            hue_diff = abs(hsv[0] - base_hue)
            if hue_diff > 180:
                hue_diff = 180 - (hue_diff - 180)
            score = max(30 - abs(30 - hue_diff), 0) 
            print("analogous ", score,  hue_diff, base_hue)
            total_score += score
            num_comparisons += 1

        average_score = total_score / num_comparisons
        normalized_score = average_score / 30 
        return normalized_score    

    def calculate_triadic_score(self, hsv_colors):
        base_hue = hsv_colors[0][0]
        total_score = 0
        num_comparisons = 0

        for hsv in hsv_colors[1:]:
            hue_diff = abs(hsv[0] - base_hue)
            if hue_diff > 180:
                hue_diff = 180 - (hue_diff - 180)
            score = max(120 - abs(120 - hue_diff), 0) 
            print("triadic ", score,  hue_diff, base_hue)
            total_score += score
            num_comparisons += 1
        
        average_score = total_score / num_comparisons
        normalized_score = average_score / 120 
        return normalized_score 
    
    
    def score_color_harmony(self) -> float:
        hsv_colors = [self.rgb_to_hsv(rgb) for rgb in self.palette]
        complementary_score = self.calculate_complementary_score(hsv_colors)
        analogous_score = self.calculate_analogous_score(hsv_colors)
        triadic_score = self.calculate_triadic_score(hsv_colors)

        harmony_score = {
            "complementary": complementary_score,
            "analogous": analogous_score,
            "triadic": triadic_score 
        }

        print(harmony_score)
        if complementary_score < 0.5 and analogous_score < 0.5 and triadic_score < 0.5:
            warning = ColorAnalysisWarning()
            warning.description = (
                f"The color palette is very sparse, try complementary colors for contrast and vibrancy,"
                f" analogous for balance or triadic for balance and dynamism"
            )
            self.module_score.warnings.append(warning)
        else:
            if complementary_score < 0.5 and analogous_score > 0.5:
                warning = ColorAnalysisWarning()
                warning.description = (
                    f"The color palette lacks some contrast, this might make your website look bland or hard "
                    f"to read, try using some complementary colors to get some contrast"
                )
                self.module_score.warnings.append(warning)
            if analogous_score < 0.3:
                warning = ColorAnalysisWarning()
                warning.description = (
                    f"The color palette might use some cohesiveness, try adding more similar colors to make "
                    f"the website more harmonious and cohesive"
                )
                self.module_score.warnings.append(warning)
            if triadic_score < 0.3:
                warning = ColorAnalysisWarning()
                warning.description = (
                    f"The color palette might use some balance, using some triadic colors adds balance and "
                    f"dynamism"
                )
                self.module_score.warnings.append(warning)

        complementary_threshold = 0.6
        analogous_threshold = 0.4
        triadic_threshold = 0.4

        weighted_complementary_score = max(((complementary_threshold - abs(complementary_threshold - complementary_score)) / complementary_threshold), 1)
        weighted_analogous_score = max(((analogous_threshold - abs(analogous_threshold - analogous_score)) / analogous_threshold), 1)
        weighted_triadic_score = max(((triadic_threshold - abs(triadic_threshold - triadic_score)) / triadic_threshold), 1)

        score = (weighted_complementary_score + weighted_analogous_score + weighted_triadic_score) / 3
                
        return score


    def calculate_score(self, subscores : list[float]) -> None:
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
        self.palette = list(color_thief.get_palette(color_count=6))
        print("Palette: ", self.palette)

        subscores = []
        subscores.append(self.score_color_compatibility())
        subscores.append(self.score_color_harmony())

        # Adding sugested colors to use       
        if len(self.suggested_colors) > 0:
            warning = ColorAnalysisWarning()
            warning.description = (
                  f"Consider using one of these colors to improve the color harmony / contrast with the main colors of your website"
            )
            warning.colors_suggested = self.suggested_colors
        self.calculate_score(subscores)

        return self.module_score