from ui_scorer.models import Module, ModuleScore, ModuleWarning
from transformers import AutoImageProcessor, AutoModelForImageClassification
from PIL import Image
import pytesseract
import torch
import cv2
import torch.nn.functional as F



class FontAnalysisScorer(Module):
    def __init__(self) -> None:
        self.processor: AutoImageProcessor = AutoImageProcessor.from_pretrained("gaborcselle/font-identifier")
        self.model: AutoModelForImageClassification = AutoModelForImageClassification.from_pretrained("gaborcselle/font-identifier")
        return
    
    def preprocess_image(self, image_path):
        # Read the image with OpenCV
        image = cv2.imread(image_path)
        
        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Apply Gaussian blur to remove noise
        blur = cv2.GaussianBlur(gray, (5, 5), 0)
        
        # Apply thresholding to binarize the image
        _, thresh = cv2.threshold(blur, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
        
        return thresh


    def get_text_data(self, image):
        # Use Tesseract to get data with detailed information
        custom_config = r'--oem 3 --psm 4'
        data = pytesseract.image_to_data(image, config=custom_config, output_type=pytesseract.Output.DICT)
        return data
    
    def group_by_paragraph(self, data, line_gap_threshold: int=10) -> dict:
        paragraphs = {}
        current_paragraph = []
        previous_bottom = 0

        num_boxes = len(data['level'])
        for i in range(num_boxes):
            if int(data['conf'][i]) > 0:  # Ignore boxes with negative or zero confidence
                (x, y, w, h) = (data['left'][i], data['top'][i], data['width'][i], data['height'][i])
                bottom = y + h

                if current_paragraph and (y - previous_bottom) > line_gap_threshold:
                    # Close the current paragraph and start a new one
                    paragraphs[len(paragraphs)] = current_paragraph
                    current_paragraph = []

                current_paragraph.append((x, y, x + w, y + h))
                previous_bottom = bottom

        if current_paragraph:
            paragraphs[len(paragraphs)] = current_paragraph

        return paragraphs
    
    def detect_fonts(self, paragraphs: dict, pil_image: Image, confidence_threshold: float=0.6) -> set[str]:
        font_labels = set()  # To store unique font labels

        # Iterate over each detected paragraph
        for par_num, lines in paragraphs.items():
            # Merge bounding boxes for all lines in a paragraph
            x1 = min(line[0] for line in lines)
            y1 = min(line[1] for line in lines)
            x2 = max(line[2] for line in lines)
            y2 = max(line[3] for line in lines)
            
            # Crop the text region from the image
            region = pil_image.crop((x1, y1, x2, y2))
            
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
                font_labels.add(font_label)

        return font_labels


    def score(self, image_path: str) -> dict:        
        # Preprocess the image
        image = self.preprocess_image(image_path)

        # Convert the preprocessed image to PIL format
        pil_image = Image.fromarray(image)

        # Use Tesseract to detect text regions
        data = self.get_text_data(image)

        # Group text regions by paragraph
        paragraphs = self.group_by_paragraph(data)
        # Detect fonts per text region
        font_labels = self.detect_fonts(paragraphs=paragraphs, pil_image=pil_image)
        num_fonts = len(font_labels)

        module_score = ModuleScore(self.__class__.__name__)
        warning = ModuleWarning()
        
        if num_fonts == 0:
            module_score.score = 0
            warning.description = (
                f"No font was detected"
            )   
        elif num_fonts == 1:
            module_score.score = 0.95
            warning.description = (
                f"Fonts detected: {num_fonts}\n"
                f"Having just one font is fine as long as you make sure you are using "
                f"different font sizes"
            )   
        elif num_fonts == 2:
            module_score.score = 1
            warning.description = (
                f"Fonts detected: {num_fonts}\n"
            )
        elif num_fonts == 3:
            module_score.score = 1
            warning.description = (
                f"Fonts detected: {num_fonts}\n"
                f"The maximum recommended number of fonts is 3, be careful if you consider "
                f"adding another one and try different sizes and colors of the fonts already "
                f"used instead"
            )
        else:
            module_score.score = 0.5
            warning.description = (
                f"Fonts detected: {num_fonts}\n"
                f"The maximum recommended number of fonts for a website is 3, "
                f"consider using different sizes or colors of the same fonts instead"
            )
        
        module_score.warnings.append(warning)


        return module_score
        
