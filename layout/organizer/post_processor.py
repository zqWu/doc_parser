from .processor_hub import process_instances


class PostProcessor:
    def __init__(self, predictor):
        self.predictor = predictor
        pass

    def process(self, cv2_image):
        instances = self.predictor(cv2_image)
        page_elements = process_instances("doclaynet", instances, cv2_image)
        return page_elements
