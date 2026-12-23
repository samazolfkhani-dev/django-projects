
import os
import sys
from pathlib import Path

import django

from django.core.files import File
from django.db import transaction
from PIL import Image as PILImage


# --------------------------------------------------
# Django setup
# --------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(BASE_DIR))

os.environ.setdefault(
    "DJANGO_SETTINGS_MODULE",
    "config.settings"
)

django.setup()


from annotations.models import Image, CariesRegion


# --------------------------------------------------
# Dataset path
# --------------------------------------------------

DATASET_DIR = BASE_DIR / "dental data" / "amirhossein"


# --------------------------------------------------
# Read and validate YOLO labels
# --------------------------------------------------

def read_labels(label_path):

    regions = []

    with open(label_path, "r") as file:

        for line_number, line in enumerate(file, start=1):

            if not line.strip():
                continue

            values = line.split()

            if len(values) != 5:
                raise ValueError(
                    f"Invalid label format: {label_path}, "
                    f"line {line_number}"
                )

            class_id = int(values[0])

            center_x = float(values[1])
            center_y = float(values[2])

            width = float(values[3])
            height = float(values[4])

            if class_id < 0:
                raise ValueError(
                    f"Invalid class ID in {label_path}"
                )

            if not (
                0 <= center_x <= 1
                and 0 <= center_y <= 1
                and 0 < width <= 1
                and 0 < height <= 1
            ):
                raise ValueError(
                    f"Invalid coordinates in {label_path}, "
                    f"line {line_number}"
                )

            x_min = center_x - width / 2
            y_min = center_y - height / 2

            x_max = center_x + width / 2
            y_max = center_y + height / 2

            if not (
                0 <= x_min < x_max <= 1
                and 0 <= y_min < y_max <= 1
            ):
                raise ValueError(
                    f"Bounding box outside image: {label_path}, "
                    f"line {line_number}"
                )

            regions.append(
                CariesRegion(
                    class_id=class_id,
                    center_x=center_x,
                    center_y=center_y,
                    width=width,
                    height=height,
                    source_line=line_number
                )
            )

    return regions


# --------------------------------------------------
# Import dataset
# --------------------------------------------------

def import_dataset():

    if not DATASET_DIR.is_dir():
        raise FileNotFoundError(
            f"Dataset directory not found: {DATASET_DIR}"
        )

    image_paths = sorted(
        DATASET_DIR.rglob("*.jpg")
    )

    if not image_paths:
        raise ValueError(
            "No JPG images found in dataset."
        )

    imported_images = 0
    imported_regions = 0

    for image_path in image_paths:

        label_path = image_path.with_suffix(".txt")

        if not label_path.is_file():
            raise FileNotFoundError(
                f"Label file missing: {label_path}"
            )

        # Validate image before importing
        with PILImage.open(image_path) as image:
            image.verify()

        # Read all labels before changing database
        regions = read_labels(label_path)

        relative_key = image_path.relative_to(
            DATASET_DIR
        ).as_posix()

        print(f"\nImporting: {relative_key}")

        with transaction.atomic():

            image_obj, created = Image.objects.get_or_create(
                source_key=relative_key,
                defaults={
                    "is_active": False
                }
            )

            # Save image file only if it is not already stored
            if not image_obj.image:

                with open(image_path, "rb") as file:
                    image_obj.image.save(
                        f"dental_dataset/{relative_key}",
                        File(file),
                        save=True
                    )

            # Replace previous imported regions for this image
            CariesRegion.objects.filter(
                image=image_obj
            ).delete()

            for region in regions:
                region.image = image_obj

            CariesRegion.objects.bulk_create(regions)

        imported_images += 1
        imported_regions += len(regions)

        print(
            f"  Image ID: {image_obj.id}"
        )

        print(
            f"  Regions imported: {len(regions)}"
        )

    print("\n========== IMPORT SUMMARY ==========")

    print(f"Imported images: {imported_images}")
    print(f"Imported regions: {imported_regions}")

    print("\nDataset import completed.")


if __name__ == "__main__":

    import_dataset()
