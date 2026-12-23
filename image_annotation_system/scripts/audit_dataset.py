
from pathlib import Path

from PIL import Image

BASE_DIR = Path(__file__).resolve().parent.parent
DATASET_DIR = BASE_DIR / "dental data" / "amirhossein"

def audit_dataset():

    total_images = 0
    total_boxes = 0
    errors = []

    for image_path in DATASET_DIR.rglob("*.jpg"):

        label_path = image_path.with_suffix(".txt")

        print(f"\nChecking: {image_path.name}")

        if not label_path.exists():

            errors.append(
                f"Missing label file: {label_path}"
            )

            continue

        try:

            with Image.open(image_path) as image:
                image_width, image_height = image.size

        except Exception as error:

            errors.append(
                f"Invalid image: {image_path} - {error}"
            )

            continue

        total_images += 1

        print(f"Image size: {image_width} x {image_height}")

        with open(label_path, "r") as file:

            lines = file.readlines()

        for line_number, line in enumerate(lines, start=1):

            values = line.strip().split()

            if len(values) != 5:

                errors.append(
                    f"Invalid format: {label_path}, line {line_number}"
                )

                continue

            try:

                class_id = int(values[0])

                center_x = float(values[1])
                center_y = float(values[2])

                width = float(values[3])
                height = float(values[4])

            except ValueError:

                errors.append(
                    f"Invalid numeric values: {label_path}, line {line_number}"
                )

                continue

            if class_id not in [0, 1]:

                errors.append(
                    f"Unknown class ID: {class_id} in {label_path}"
                )

            if not (
                0 <= center_x <= 1
                and 0 <= center_y <= 1
                and 0 < width <= 1
                and 0 < height <= 1
            ):

                errors.append(
                    f"Coordinates out of range: {label_path}, line {line_number}"
                )

                continue

            x_min = center_x - width / 2
            y_min = center_y - height / 2

            x_max = center_x + width / 2
            y_max = center_y + height / 2

            if not (
                0 <= x_min < x_max <= 1
                and 0 <= y_min < y_max <= 1
            ):

                errors.append(
                    f"Bounding box outside image: {label_path}, line {line_number}"
                )

                continue

            total_boxes += 1

            print(
                f"  Box {line_number}: "
                f"class={class_id}, "
                f"x={center_x:.3f}, "
                f"y={center_y:.3f}, "
                f"w={width:.3f}, "
                f"h={height:.3f}"
            )

    print("\n========== AUDIT SUMMARY ==========")

    print(f"Total images: {total_images}")
    print(f"Total valid boxes: {total_boxes}")
    print(f"Total errors: {len(errors)}")

    if errors:

        print("\n========== ERRORS ==========")

        for error in errors:
            print(error)

    else:

        print("\nDataset structure looks valid.")


if __name__ == "__main__":

    audit_dataset()
