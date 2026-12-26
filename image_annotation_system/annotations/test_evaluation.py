from django.test import SimpleTestCase

from .evaluation import (
    calculate_iou,
    calculate_score,
    validate_box
)


class EvaluationTests(SimpleTestCase):

    def setUp(self):

        self.box_a = {
            "x_min": 0.2,
            "y_min": 0.2,
            "x_max": 0.6,
            "y_max": 0.6
        }

        self.box_b = {
            "x_min": 0.2,
            "y_min": 0.2,
            "x_max": 0.6,
            "y_max": 0.6
        }

    def test_perfect_iou(self):

        iou = calculate_iou(
            self.box_a,
            self.box_b
        )

        self.assertEqual(iou, 1.0)

    def test_no_overlap(self):

        box_c = {
            "x_min": 0.7,
            "y_min": 0.7,
            "x_max": 0.9,
            "y_max": 0.9
        }

        iou = calculate_iou(
            self.box_a,
            box_c
        )

        self.assertEqual(iou, 0.0)

    def test_invalid_box(self):

        invalid_box = {
            "x_min": -0.2,
            "y_min": 0.2,
            "x_max": 0.6,
            "y_max": 0.6
        }

        with self.assertRaises(ValueError):

            validate_box(invalid_box)

    def test_duplicate_student_selections(self):

        ground_truth = [
            self.box_a
        ]

        student_boxes = [
            self.box_a,
            self.box_b
        ]

        result = calculate_score(
            ground_truth,
            student_boxes
        )

        self.assertEqual(
            result["true_positives"],
            1
        )

        self.assertEqual(
            result["false_positives"],
            1
        )

        self.assertEqual(
            result["false_negatives"],
            0
        )

        self.assertEqual(
            result["score"],
            50.0
        )

    def test_missing_region(self):

        ground_truth = [
            self.box_a,
            {
                "x_min": 0.7,
                "y_min": 0.7,
                "x_max": 0.9,
                "y_max": 0.9
            }
        ]

        student_boxes = [
            self.box_a
        ]

        result = calculate_score(
            ground_truth,
            student_boxes
        )

        self.assertEqual(
            result["true_positives"],
            1
        )

        self.assertEqual(
            result["false_negatives"],
            1
        )

        self.assertEqual(
            result["score"],
            50.0
        )

    def test_empty_boxes(self):

        result = calculate_score(
            [],
            []
        )

        self.assertEqual(
            result["score"],
            100.0
        )

