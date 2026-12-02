"""
SMART ECO BIN — Multi-Object Waste Detector Training & Validation Pipeline
=========================================================================
Reproducible fine-tuning and export pipeline for training a multi-object waste detector
on the open-source TACO (Trash Annotations in Context) dataset.

Dataset Provenance & Licensing:
- Dataset: TACO (Trash Annotations in Context)
- Source Repository: https://github.com/pedropro/TACO
- Official License: Creative Commons Attribution 4.0 International (CC BY 4.0)
- Format: COCO format bounding boxes and instance segmentation polygons.

Output Model:
- Architecture: YOLOv8 Nano (Ultralytics)
- Candidate output directory: ml/model/candidates (the active checkpoint is never replaced)

Usage:
    # 1. Preview training configuration and dataset requirements (Dry-run mode):
    python ml/train_waste_detector.py --dry-run

    # 2. Export genuine generic COCO SSDLite weights for reference only:
    python ml/train_waste_detector.py --export-pretrained --output-dir ml/model/candidates

    # 3. Validate existing TACO dataset annotations:
    python ml/train_waste_detector.py --validate-dataset --dataset-dir data/taco

    # 4. Convert TACO COCO annotations to YOLO format:
    python ml/train_waste_detector.py --convert-taco --dataset-dir data/taco

    # 5. Train and evaluate a candidate on separate validation and test splits:
    python ml/train_waste_detector.py --dataset-dir data/taco --epochs 50 --framework yolo
"""

import os
import sys
import json
import shutil
import argparse
import logging
from typing import Dict, List, Any, Tuple, Optional

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("ecosort.train_detector")

# Canonical Category Taxonomy Mappings (from TACO 60 classes to SMART ECO BIN disposal streams)
TACO_TO_ECOSORT_MAPPING = {
    # Wet / Biodegradable
    "Food waste": "food_waste",
    "Vegetable scrap": "vegetable_scraps",
    "Fruit peel": "fruit_peels",

    # Dry / Recyclable Paper & Cardboard
    "Corrugated cardboard": "cardboard_box",
    "Cardboard box": "cardboard_box",
    "Cardboard blister pack": "cardboard",
    "Magazine paper": "paper",
    "Tissues": "paper",
    "Wrapping paper": "paper",
    "Normal paper": "paper",
    "Paper bag": "paper",

    # Dry / Recyclable Plastics
    "Clear plastic bottle": "plastic_bottle",
    "Other plastic bottle": "plastic_bottle",
    "Plastic bottle cap": "plastic",
    "Plastic cup": "cup",
    "Plastic lid": "plastic",
    "Disposable plastic cup": "cup",

    # Dry / Recyclable Metals
    "Drink can": "metal_can",
    "Food can": "metal_can",
    "Aerosol": "metal_can",
    "Aluminium foil": "metal",
    "Metal bottle cap": "metal",

    # Dry / Recyclable Glass
    "Glass bottle": "glass_bottle",
    "Broken glass": "white-glass",
    "Glass jar": "white-glass",

    # Hazardous / E-Waste
    "Battery": "battery",

    # Manual Review / Residual / Composite
    "Plastic film": "plastic_packaging",
    "Crisp packet": "plastic_packaging",
    "Other plastic wrapper": "plastic_packaging",
    "Single-use carrier bag": "plastic_packaging",
    "Polypropylene bag": "plastic_packaging",
    "Styrofoam piece": "trash",
    "Other plastic": "trash",
    "Unlabeled litter": "trash"
}

TARGET_CLASSES = [
    "cardboard_box",
    "cardboard",
    "paper",
    "plastic_bottle",
    "plastic",
    "cup",
    "metal_can",
    "metal",
    "glass_bottle",
    "white-glass",
    "food_waste",
    "vegetable_scraps",
    "fruit_peels",
    "battery",
    "plastic_packaging",
    "trash"
]


def candidate_output_path(output_dir: str, filename: str) -> str:
    """Choose a new candidate filename without replacing an existing checkpoint."""
    os.makedirs(output_dir, exist_ok=True)
    stem, extension = os.path.splitext(filename)
    candidate = os.path.join(output_dir, f"{stem}_candidate{extension}")
    suffix = 1
    while os.path.exists(candidate):
        candidate = os.path.join(output_dir, f"{stem}_candidate_{suffix}{extension}")
        suffix += 1
    return candidate


def confusion_error_counts(matrix: Any, class_names: List[str]) -> Dict[str, Any]:
    """Derive per-class false-positive and false-negative counts from YOLO's test matrix."""
    values = matrix.tolist() if hasattr(matrix, "tolist") else matrix
    expected_size = len(class_names) + 1
    if len(values) != expected_size or any(len(row) != expected_size for row in values):
        raise ValueError("Detection confusion matrix must include one background row and column.")

    per_class = {}
    for class_id, class_name in enumerate(class_names):
        true_positives = values[class_id][class_id]
        false_positives = sum(values[class_id]) - true_positives
        false_negatives = sum(row[class_id] for row in values) - true_positives
        per_class[class_name] = {
            "false_positives": int(false_positives),
            "false_negatives": int(false_negatives)
        }

    return {
        "false_positives": sum(item["false_positives"] for item in per_class.values()),
        "false_negatives": sum(item["false_negatives"] for item in per_class.values()),
        "per_class": per_class
    }


def validate_taco_dataset(dataset_dir: str) -> Tuple[bool, str, Dict[str, Any]]:
    """
    Validates whether a TACO dataset directory contains valid COCO annotations
    and corresponding image assets.
    """
    candidate_annotation_files = [
        os.path.join(dataset_dir, "annotations.json"),
        os.path.join(dataset_dir, "data", "annotations.json"),
        os.path.join(dataset_dir, "annotations_unofficial.json")
    ]
    ann_file = None
    for p in candidate_annotation_files:
        if os.path.exists(p):
            ann_file = p
            break

    if not ann_file:
        return False, f"Annotations file (annotations.json) not found in {dataset_dir}.", {}

    try:
        with open(ann_file, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception as e:
        return False, f"Failed to parse annotations JSON: {e}", {}

    required_keys = ["images", "annotations", "categories"]
    for k in required_keys:
        if k not in data:
            return False, f"Invalid COCO schema: missing '{k}' key.", {}

    images = data.get("images", [])
    annotations = data.get("annotations", [])
    categories = data.get("categories", [])

    stats = {
        "annotations_file": ann_file,
        "total_images": len(images),
        "total_annotations": len(annotations),
        "total_categories": len(categories),
        "category_names": [c.get("name") for c in categories]
    }
    return True, "TACO dataset annotations successfully validated.", stats


def convert_taco_to_yolo(
    dataset_dir: str,
    output_dir: str,
    val_split: float = 0.2,
    test_split: float = 0.1
) -> Dict[str, Any]:
    """
    Converts TACO COCO-format annotations to YOLO format label files
    with train/val directory splits.
    """
    is_valid, msg, stats = validate_taco_dataset(dataset_dir)
    if not is_valid:
        raise ValueError(f"Cannot convert: {msg}")
    if val_split < 0 or test_split < 0 or val_split + test_split >= 1:
        raise ValueError("Validation and test splits must be non-negative and sum to less than 1.")

    ann_file = stats["annotations_file"]
    with open(ann_file, "r", encoding="utf-8") as f:
        coco_data = json.load(f)

    cat_id_to_target = {}
    for cat in coco_data["categories"]:
        taco_name = cat["name"]
        ecosort_name = TACO_TO_ECOSORT_MAPPING.get(taco_name)
        if ecosort_name in TARGET_CLASSES:
            cat_id_to_target[cat["id"]] = TARGET_CLASSES.index(ecosort_name)

    img_id_to_ann = {}
    for ann in coco_data.get("annotations", []):
        img_id = ann["image_id"]
        img_id_to_ann.setdefault(img_id, []).append(ann)

    images = list(coco_data.get("images", []))
    import random
    random.seed(42)
    random.shuffle(images)

    train_end = int(len(images) * (1.0 - val_split - test_split))
    val_end = train_end + int(len(images) * val_split)
    train_images = images[:train_end]
    val_images = images[train_end:val_end]
    test_images = images[val_end:]
    annotation_root = os.path.dirname(os.path.abspath(ann_file))
    dataset_root = os.path.realpath(dataset_dir)

    for split_name, split_set in [
        ("train", train_images),
        ("val", val_images),
        ("test", test_images)
    ]:
        img_dest_dir = os.path.join(output_dir, "images", split_name)
        lbl_dest_dir = os.path.join(output_dir, "labels", split_name)
        os.makedirs(img_dest_dir, exist_ok=True)
        os.makedirs(lbl_dest_dir, exist_ok=True)

        for img_info in split_set:
            img_id = img_info["id"]
            file_name = img_info["file_name"]
            img_w = float(img_info.get("width", 1))
            img_h = float(img_info.get("height", 1))

            base_name = os.path.splitext(os.path.basename(file_name))[0]
            extension = os.path.splitext(file_name)[1] or ".jpg"
            output_name = f"{img_id}_{base_name}{extension}"
            lbl_file = os.path.join(lbl_dest_dir, f"{img_id}_{base_name}.txt")

            source_candidates = [
                os.path.join(annotation_root, file_name),
                os.path.join(dataset_root, file_name),
                os.path.join(dataset_root, "data", file_name)
            ]
            source_path = None
            for candidate in source_candidates:
                try:
                    is_within_dataset = (
                        os.path.commonpath([dataset_root, os.path.realpath(candidate)]) == dataset_root
                    )
                except ValueError:
                    is_within_dataset = False
                if is_within_dataset and os.path.isfile(candidate):
                    source_path = candidate
                    break
            if source_path is None:
                raise FileNotFoundError(f"Image file referenced by annotations is missing: {file_name}")
            shutil.copy2(source_path, os.path.join(img_dest_dir, output_name))

            boxes_yolo = []
            for ann in img_id_to_ann.get(img_id, []):
                cat_id = ann["category_id"]
                target_cls = cat_id_to_target.get(cat_id)
                if target_cls is None:
                    continue
                bbox = ann.get("bbox", [])
                if len(bbox) == 4 and img_w > 0 and img_h > 0:
                    x, y, w, h = bbox
                    x_center = (x + w / 2.0) / img_w
                    y_center = (y + h / 2.0) / img_h
                    norm_w = w / img_w
                    norm_h = h / img_h
                    # Clamp to [0, 1]
                    x_center = max(0.0, min(1.0, x_center))
                    y_center = max(0.0, min(1.0, y_center))
                    norm_w = max(0.0, min(1.0, norm_w))
                    norm_h = max(0.0, min(1.0, norm_h))
                    boxes_yolo.append(f"{target_cls} {x_center:.6f} {y_center:.6f} {norm_w:.6f} {norm_h:.6f}")

            with open(lbl_file, "w", encoding="utf-8") as f:
                f.write("\n".join(boxes_yolo))

    # Generate dataset YAML
    yaml_path = os.path.join(output_dir, "taco_ecosort.yaml")
    generate_yolo_dataset_yaml(yaml_path, output_dir)
    return {
        "converted_images": len(images),
        "train_count": len(train_images),
        "val_count": len(val_images),
        "test_count": len(test_images),
        "yaml": yaml_path
    }


def generate_yolo_dataset_yaml(output_path: str, dataset_root: str):
    """Generates YOLOv8 dataset configuration yaml file."""
    yaml_content = f"""# SMART ECO BIN — Mixed Waste Detection Dataset Configuration
# Derived from TACO (CC BY 4.0: https://github.com/pedropro/TACO)

path: {os.path.abspath(dataset_root)}
train: images/train
val: images/val
test: images/test

names:
"""
    for idx, name in enumerate(TARGET_CLASSES):
        yaml_content += f"  {idx}: {name}\n"

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(yaml_content)
    logger.info(f"Generated dataset YAML configuration at: {output_path}")


def export_pretrained_weights(output_dir: str = "ml/model/candidates") -> str:
    """
    Exports generic COCO SSDLite reference weights without replacing the active checkpoint.
    """
    import torch
    import torchvision.models.detection as d

    os.makedirs(output_dir, exist_ok=True)
    target_path = candidate_output_path(output_dir, "ssdlite_coco_pretrained.pt")

    logger.info("Instantiating genuine PyTorch SSDLite320-MobileNetV3 detector...")
    weights = d.SSDLite320_MobileNet_V3_Large_Weights.COCO_V1
    model = d.ssdlite320_mobilenet_v3_large(weights=weights)
    categories = weights.meta.get("categories", [])

    checkpoint_payload = {
        "architecture": "ssdlite320_mobilenet_v3_large",
        "num_classes": len(categories),
        "classes": categories,
        "model_state_dict": model.state_dict(),
        "source": "PyTorch TorchVision SSDLite MobileNetV3 (COCO_V1 Genuine Pretrained)",
        "license": "BSD-3-Clause",
        "compatibility": "SMART ECO BIN detector_service TorchVisionDetectorBackend"
    }

    torch.save(checkpoint_payload, target_path)
    logger.info(f"Successfully exported genuine waste detector weights to: {target_path} ({os.path.getsize(target_path)/(1024*1024):.2f} MB)")
    return target_path


def parse_args():
    parser = argparse.ArgumentParser(description="SMART ECO BIN Waste Detector Training Pipeline")
    parser.add_argument("--dry-run", action="store_true", help="Validates configuration and prerequisites without training.")
    parser.add_argument("--validate-dataset", action="store_true", help="Validates TACO annotations schema and integrity.")
    parser.add_argument("--convert-taco", action="store_true", help="Converts TACO annotations to YOLO format.")
    parser.add_argument("--dataset-output-dir", type=str, default="", help="Output directory for converted images, labels, and dataset YAML.")
    parser.add_argument("--export-pretrained", action="store_true", help="Exports generic COCO SSDLite reference weights into the candidate directory.")
    parser.add_argument("--dataset-dir", type=str, default="data/taco", help="Root directory containing TACO dataset.")
    parser.add_argument("--framework", type=str, default="yolo", choices=["yolo"], help="Implemented training framework.")
    parser.add_argument("--model-base", type=str, default="yolov8n.pt", help="Pretrained base model.")
    parser.add_argument("--epochs", type=int, default=50, help="Number of training epochs.")
    parser.add_argument("--batch-size", type=int, default=16, help="Training batch size.")
    parser.add_argument("--imgsz", type=int, default=640, help="Inference and training image resolution.")
    parser.add_argument("--output-dir", type=str, default="ml/model/candidates", help="Directory for new candidate weights and validation reports.")
    parser.add_argument("--export-only", action="store_true", help="Copies existing trained weights to output directory.")
    parser.add_argument("--weights-path", type=str, default="", help="Path to trained weights file for export.")
    return parser.parse_args()


def main():
    args = parse_args()
    logger.info("=== SMART ECO BIN Waste Object Detector Pipeline ===")

    # 1. Export pretrained real weights
    if args.export_pretrained:
        target = export_pretrained_weights(args.output_dir)
        logger.info(f"Model export complete: {target}")
        return

    # 2. Validate TACO dataset
    if args.validate_dataset:
        is_valid, msg, stats = validate_taco_dataset(args.dataset_dir)
        if is_valid:
            logger.info(f"[SUCCESS] {msg}")
            logger.info(f"- Images: {stats['total_images']}")
            logger.info(f"- Annotations: {stats['total_annotations']}")
            logger.info(f"- Categories ({stats['total_categories']}): {stats['category_names'][:10]}...")
        else:
            logger.error(f"[FAILED] {msg}")
            sys.exit(1)
        return

    # 3. Convert TACO COCO to YOLO format
    if args.convert_taco:
        yolo_out = args.dataset_output_dir or args.dataset_dir
        logger.info(f"Converting TACO dataset from {args.dataset_dir} to {yolo_out}...")
        results = convert_taco_to_yolo(args.dataset_dir, yolo_out)
        logger.info(f"[SUCCESS] Converted {results['converted_images']} images (train: {results['train_count']}, val: {results['val_count']}, test: {results['test_count']})")
        logger.info(f"Dataset YAML: {results['yaml']}")
        return

    # 4. Dry-run mode: Comprehensive environment & feasibility report
    if args.dry_run:
        import torch
        import shutil

        total, used, free = shutil.disk_usage(".")
        free_gb = free / (1024 ** 3)
        cuda_avail = torch.cuda.is_available()

        logger.info("[DRY-RUN] Environment & Feasibility Audit:")
        logger.info(f"- Python Version: {sys.version.split()[0]}")
        logger.info(f"- PyTorch Version: {torch.__version__}")
        logger.info(f"- Hardware Device: {'CUDA GPU (' + torch.cuda.get_device_name(0) + ')' if cuda_avail else 'CPU Only (Training large models is compute-limited)'}")
        logger.info(f"- Disk Storage Free: {free_gb:.2f} GB (minimum 5 GB required for training)")
        logger.info(f"- Target Architecture: YOLOv8 Nano (Ultralytics)")
        logger.info(f"- Target Classes ({len(TARGET_CLASSES)}): {', '.join(TARGET_CLASSES)}")
        logger.info(f"- Configured Dataset Directory: {os.path.abspath(args.dataset_dir)}")

        is_valid, msg, stats = validate_taco_dataset(args.dataset_dir)
        if is_valid:
            logger.info(f"- TACO Dataset: FOUND and validated ({stats['total_images']} images, {stats['total_annotations']} annotations)")
        else:
            logger.info(f"- TACO Dataset: NOT FOUND ({msg})")
            logger.info("  To download and prepare the open-source TACO dataset (CC BY 4.0):")
            logger.info("    1. git clone https://github.com/pedropro/TACO.git data/taco")
            logger.info("    2. python data/taco/download.py")
            logger.info(f"    3. python ml/train_waste_detector.py --convert-taco --dataset-dir data/taco")

        try:
            import ultralytics
            logger.info(f"- Ultralytics YOLO: Installed ({ultralytics.__version__})")
        except ImportError:
            logger.info("- Ultralytics YOLO: Not installed; candidate detector training is unavailable")

        logger.info("[DRY-RUN] Prerequisite audit complete with zero mutations.")
        return

    # 5. Export only
    if args.export_only:
        if not args.weights_path or not os.path.exists(args.weights_path):
            logger.error(f"Cannot export: weights file '{args.weights_path}' not found.")
            sys.exit(1)
        dest_path = candidate_output_path(args.output_dir, "waste_detector.pt")
        shutil.copyfile(args.weights_path, dest_path)
        logger.info(f"Successfully exported candidate weights to: {dest_path}")
        return

    # 6. Training Execution
    logger.info(f"Executing training on {args.dataset_dir} via {args.framework}...")
    is_valid, msg, stats = validate_taco_dataset(args.dataset_dir)
    if not is_valid:
        logger.error(f"Cannot begin training: {msg}")
        logger.error("Please download the TACO dataset or run with --dry-run for instructions.")
        sys.exit(1)

    if args.framework == "yolo":
        try:
            from ultralytics import YOLO
        except ImportError:
            logger.error("Error: 'ultralytics' package required for YOLO training. Install via: pip install ultralytics")
            sys.exit(1)
        dataset_yaml = os.path.join(args.dataset_dir, "taco_ecosort.yaml")
        if not os.path.exists(dataset_yaml):
            generate_yolo_dataset_yaml(dataset_yaml, args.dataset_dir)
        model = YOLO(args.model_base)
        results = model.train(
            data=dataset_yaml,
            epochs=args.epochs,
            imgsz=args.imgsz,
            batch=args.batch_size,
            device="0" if os.environ.get("CUDA_VISIBLE_DEVICES") else "cpu",
            project="runs/detect",
            name="waste_detector"
        )
        best_weights = getattr(getattr(model, "trainer", None), "best", None)
        if not best_weights or not os.path.exists(best_weights):
            raise RuntimeError("Training finished without producing a best checkpoint.")
        dest_path = candidate_output_path(args.output_dir, "waste_detector.pt")
        shutil.copyfile(best_weights, dest_path)
        logger.info(f"Training complete! Candidate model exported to: {dest_path}")

        evaluation_model = YOLO(dest_path)
        confusion_matrix_data = {}

        def capture_confusion_matrix(validator):
            confusion_matrix = getattr(validator, "confusion_matrix", None)
            matrix = getattr(confusion_matrix, "matrix", None)
            if matrix is not None:
                confusion_matrix_data["matrix"] = matrix.copy()

        evaluation_model.add_callback("on_val_end", capture_confusion_matrix)
        evaluation = evaluation_model.val(
            data=dataset_yaml,
            split="test",
            imgsz=args.imgsz,
            device="0" if os.environ.get("CUDA_VISIBLE_DEVICES") else "cpu",
            conf=0.25,
            iou=0.45
        )
        metrics = evaluation.results_dict
        required_metric_keys = (
            "metrics/precision(B)",
            "metrics/recall(B)",
            "metrics/mAP50(B)",
            "metrics/mAP50-95(B)"
        )
        missing_metrics = [key for key in required_metric_keys if key not in metrics]
        if missing_metrics:
            raise RuntimeError(f"Test evaluation did not return required metrics: {missing_metrics}")
        if "matrix" not in confusion_matrix_data:
            raise RuntimeError("Test evaluation did not expose a detection confusion matrix.")
        precision = float(metrics["metrics/precision(B)"])
        recall = float(metrics["metrics/recall(B)"])
        class_names = [evaluation.names[index] for index in range(len(evaluation.names))]
        error_counts = confusion_error_counts(confusion_matrix_data["matrix"], class_names)
        report = {
            "evaluation_split": "test",
            "confidence_threshold": 0.25,
            "iou_threshold": 0.45,
            "precision": precision,
            "recall": recall,
            "f1_score": (2 * precision * recall / (precision + recall)) if precision + recall else 0.0,
            "mAP50": float(metrics["metrics/mAP50(B)"]),
            "mAP50_95": float(metrics["metrics/mAP50-95(B)"]),
            "false_positives": error_counts["false_positives"],
            "false_negatives": error_counts["false_negatives"],
            "per_class": error_counts["per_class"]
        }
        box_metrics = getattr(evaluation, "box", None)
        if box_metrics is not None:
            names = getattr(evaluation, "names", {})
            for idx, class_id in enumerate(getattr(box_metrics, "ap_class_index", [])):
                class_name = names.get(int(class_id), str(class_id)) if isinstance(names, dict) else str(class_id)
                report["per_class"].setdefault(class_name, {}).update({
                    "precision": float(box_metrics.p[idx]),
                    "recall": float(box_metrics.r[idx]),
                    "f1_score": float(box_metrics.f1[idx]),
                    "mAP50": float(box_metrics.ap50[idx]),
                    "mAP50_95": float(box_metrics.ap[idx])
                })
        report_path = os.path.splitext(dest_path)[0] + "_validation_metrics.json"
        with open(report_path, "w", encoding="utf-8") as report_file:
            json.dump(report, report_file, indent=2)
        logger.info(f"Independent test-split metrics written to: {report_path}")


if __name__ == "__main__":
    main()
