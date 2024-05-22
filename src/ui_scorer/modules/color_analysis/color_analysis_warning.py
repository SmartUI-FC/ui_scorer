from src.ui_scorer.models.module_warning import ModuleWarning

COLOR_ANALYSIS_WARNINGS = {
    "fsdfasd": "Colors are not combining"
}

class ColorAnalysisWarning(ModuleWarning):
    def __init__(self, 
                 description_id: str
        ) -> None:
        self.description = COLOR_ANALYSIS_WARNINGS[description_id]