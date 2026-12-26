import math
from .models import CariesRegion

def region_to_box(region):

    return {
        "x_min": region.center_x - region.width / 2,
        "y_min": region.center_y - region.height / 2,
        "x_max": region.center_x + region.width / 2,
        "y_max": region.center_y + region.height / 2,
    }

def calculate_iou(box_a, box_b):
    validate_box(box_a)
    validate_box(box_b)
    x_left = max(
        box_a["x_min"],
        box_b["x_min"]
    )
    y_top = max(
        box_a["y_min"],
        box_b["y_min"]
    )
    x_right = min(
        box_a["x_max"],
        box_b["x_max"]
    )
    y_bottom = min(
        box_a["y_max"],
        box_b["y_max"]
    )
    intersection_width = max(
        0,
        x_right - x_left
    )
    intersection_height = max(
        0,
        y_bottom - y_top
    )
    intersection_area = (
        intersection_width * intersection_height
    )
    area_a = (
        (box_a["x_max"] - box_a["x_min"])
        *
        (box_a["y_max"] - box_a["y_min"])
    )
    area_b = (
        (box_b["x_max"] - box_b["x_min"])
        *
        (box_b["y_max"] - box_b["y_min"])
    )
    union_area = area_a + area_b - intersection_area
    if union_area == 0:
        return 0.0
    return intersection_area / union_area

def validate_box(box):

    required_keys = {
        "x_min",
        "y_min",
        "x_max",
        "y_max"
    }

    if not isinstance(box, dict):
        raise ValueError("Box must be a dictionary.")

    if not required_keys.issubset(box):
        raise ValueError("Box is missing required coordinates.")

    coordinates = [
        box["x_min"],
        box["y_min"],
        box["x_max"],
        box["y_max"]
    ]

    for value in coordinates:

        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError("Coordinates must be numeric.")

        if not math.isfinite(value):
            raise ValueError("Coordinates must be finite.")

        if not 0 <= value <= 1:
            raise ValueError("Coordinates must be between 0 and 1.")

    if box["x_min"] >= box["x_max"]:
        raise ValueError("Invalid horizontal coordinates.")

    if box["y_min"] >= box["y_max"]:
        raise ValueError("Invalid vertical coordinates.")

    return True

def match_boxes(
    ground_truth_boxes,
    student_boxes,
    iou_threshold=0.5
):

    candidates = {}

    for student_index, student_box in enumerate(student_boxes):

        candidates[student_index] = []

        for gt_index, gt_box in enumerate(ground_truth_boxes):

            iou = calculate_iou(student_box, gt_box)

            if iou >= iou_threshold:

                candidates[student_index].append(
                    (gt_index, iou)
                )

        candidates[student_index].sort(
            key=lambda item: item[1],
            reverse=True
        )

    student_order = sorted(
        range(len(student_boxes)),
        key=lambda index: (
            candidates[index][0][1]
            if candidates[index]
            else 0
        ),
        reverse=True
    )

    gt_to_student = {}

    def assign(student_index, visited):

        for gt_index, iou in candidates[student_index]:

            if gt_index in visited:
                continue

            visited.add(gt_index)

            if (
                gt_index not in gt_to_student
                or assign(gt_to_student[gt_index], visited)
            ):

                gt_to_student[gt_index] = student_index

                return True

        return False

    for student_index in student_order:

        assign(student_index, set())

    matches = []

    for gt_index, student_index in gt_to_student.items():

        iou = next(
            iou
            for candidate_gt, iou in candidates[student_index]
            if candidate_gt == gt_index
        )

        matches.append({
            "ground_truth_index": gt_index,
            "student_index": student_index,
            "iou": iou
        })

    matches.sort(
        key=lambda match: match["student_index"]
    )

    return matches

def calculate_score(
    ground_truth_boxes,
    student_boxes,
    iou_threshold=0.5
):

    matches = match_boxes(
        ground_truth_boxes,
        student_boxes,
        iou_threshold
    )

    true_positives = len(matches)

    false_positives = (
        len(student_boxes) - true_positives
    )

    false_negatives = (
        len(ground_truth_boxes) - true_positives
    )

    total = (
        true_positives
        + false_positives
        + false_negatives
    )

    if total == 0:
        score = 100.0

    else:
        score = (
            true_positives / total
        ) * 100

    return {
        "score": round(score, 2),
        "true_positives": true_positives,
        "false_positives": false_positives,
        "false_negatives": false_negatives,
        "matches": matches
    }

def evaluate_image(
    image,
    student_boxes,
    iou_threshold=0.5,
    target_class_ids=None
):
    regions = image.caries_regions.all()

    if target_class_ids is not None:
        regions = regions.filter(
            class_id__in=target_class_ids
        )

        regions = list(regions)

    if not regions:
        raise ValueError(
            "This image has no ground-truth caries regions."
        )

    ground_truth_boxes = [
        region_to_box(region)
        for region in regions
    ]

    result = calculate_score(
        ground_truth_boxes,
        student_boxes,
        iou_threshold
    )

    for match in result["matches"]:
        gt_index = match["ground_truth_index"]
        match["region_id"] = regions[gt_index].id

    return result