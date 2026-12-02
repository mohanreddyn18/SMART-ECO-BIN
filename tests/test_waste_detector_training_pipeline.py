import json
import os
import tempfile
import unittest

from PIL import Image

from ml.train_waste_detector import (
    candidate_output_path,
    confusion_error_counts,
    convert_taco_to_yolo
)


class TestWasteDetectorTrainingPipeline(unittest.TestCase):
    def test_converter_copies_images_creates_independent_splits_and_ignores_unmapped_classes(self):
        with tempfile.TemporaryDirectory() as dataset_dir:
            source_dir = os.path.join(dataset_dir, "data", "batch_1")
            os.makedirs(source_dir)
            images = []
            annotations = []
            for image_id in range(10):
                file_name = f"batch_1/{image_id}.jpg"
                Image.new("RGB", (20, 20), color="white").save(
                    os.path.join(source_dir, f"{image_id}.jpg")
                )
                images.append({
                    "id": image_id,
                    "file_name": file_name,
                    "width": 20,
                    "height": 20
                })
                annotations.extend([
                    {
                        "id": image_id * 2,
                        "image_id": image_id,
                        "category_id": 1,
                        "bbox": [2, 2, 10, 10]
                    },
                    {
                        "id": image_id * 2 + 1,
                        "image_id": image_id,
                        "category_id": 2,
                        "bbox": [4, 4, 8, 8]
                    }
                ])

            with open(os.path.join(dataset_dir, "data", "annotations.json"), "w", encoding="utf-8") as file:
                json.dump({
                    "images": images,
                    "annotations": annotations,
                    "categories": [
                        {"id": 1, "name": "Clear plastic bottle"},
                        {"id": 2, "name": "Unmapped COCO category"}
                    ]
                }, file)

            output_dir = os.path.join(dataset_dir, "converted")
            result = convert_taco_to_yolo(dataset_dir, output_dir)

            self.assertEqual(
                (result["train_count"], result["val_count"], result["test_count"]),
                (7, 2, 1)
            )
            self.assertEqual(len(os.listdir(os.path.join(output_dir, "images", "test"))), 1)
            self.assertEqual(len(os.listdir(os.path.join(output_dir, "labels", "test"))), 1)
            train_label = os.path.join(
                output_dir,
                "labels",
                "train",
                os.listdir(os.path.join(output_dir, "labels", "train"))[0]
            )
            with open(train_label, encoding="utf-8") as label_file:
                label_lines = label_file.read().splitlines()
            self.assertEqual(len(label_lines), 1)
            self.assertTrue(os.path.isfile(result["yaml"]))

    def test_candidate_export_never_overwrites_existing_model(self):
        with tempfile.TemporaryDirectory() as model_dir:
            original = os.path.join(model_dir, "waste_detector.pt")
            with open(original, "wb") as file:
                file.write(b"original")

            candidate = candidate_output_path(model_dir, "waste_detector.pt")

            self.assertEqual(os.path.basename(candidate), "waste_detector_candidate.pt")
            with open(original, "rb") as file:
                self.assertEqual(file.read(), b"original")

    def test_confusion_matrix_counts_false_positives_and_false_negatives(self):
        errors = confusion_error_counts(
            [
                [2, 1, 1],
                [0, 3, 2],
                [4, 5, 0]
            ],
            ["plastic", "paper"]
        )

        self.assertEqual(errors["false_positives"], 4)
        self.assertEqual(errors["false_negatives"], 10)
        self.assertEqual(errors["per_class"]["plastic"]["false_positives"], 2)
        self.assertEqual(errors["per_class"]["paper"]["false_negatives"], 6)


if __name__ == "__main__":
    unittest.main()
