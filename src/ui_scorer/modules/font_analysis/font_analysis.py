from ui_scorer.models import Module, ModuleScore, ModuleWarning
from transformers import AutoImageProcessor, AutoModelForImageClassification
from PIL import Image
import pytesseract
import torch
import torch.nn.functional as F



class FontAnalysisScorer(Module):
    def __init__(self) -> None:
        self.processor: AutoImageProcessor = AutoImageProcessor.from_pretrained("gaborcselle/font-identifier")
        self.model: AutoModelForImageClassification = AutoModelForImageClassification.from_pretrained("gaborcselle/font-identifier")
        return
    
    def score(self, 
              image_path: str = None) -> ModuleScore:

# Load the image
        image = Image.open(image_path).convert("RGB")
        confidence_threshold = 0.1
        # Use Tesseract to detect text regions
        boxes = pytesseract.image_to_boxes(image)
        
        font_labels = set()  # To store unique font labels

        for box in boxes.splitlines():
            # Skip empty lines
            if not box.strip():
                continue
            
            box_parts = box.split(' ')
            x, y, w, h = map(int, box_parts[1:5])

            # Tesseract coordinates are based on the bottom-left corner, while PIL uses top-left
            # Convert Tesseract coordinates to PIL coordinates
            y = image.height - y
            h = image.height - h

            # Crop the text region from the image
            region = image.crop((x, h, w, y))
            
            # Process the cropped region using the Hugging Face processor
            inputs = self.processor(images=region, return_tensors="pt")
            
            # Get predictions from the model
            with torch.no_grad():
                outputs = self.model(**inputs)
            
            # Get the predicted font label and confidence
            logits = outputs.logits
            probabilities = F.softmax(logits, dim=-1)
            confidence, predicted_class_idx = probabilities.max(-1)
            confidence = confidence.item()
            font_label = self.model.config.id2label[predicted_class_idx.item()]

            # Add the font label to the set if confidence is above the threshold
            if confidence >= confidence_threshold:
                font_labels.add((font_label, confidence))

        # Return the unique font labels detected in the image
        print(font_labels)

        module_score = ModuleScore(self.__class__.__name__)
        return module_score
        
