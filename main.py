import shutil
from pathlib import Path
import sys

import cv2
import numpy as np

# Below this variance a photo counts as blurry.
# Only valid if the image is first scaled down so its longest side is 512 px.
BLUR_THRESHOLD = 100
MAX_SIDE = 512

CONVOLUTION_KERNEL_BLURR = [
        [0,  1, 0],
        [1, -4, 1],
        [0,  1, 0]
    ]



def var_of_picture(image_path: str):
    assert Path(image_path).exists(), "Path does not exist"

    image = cv2.imread(image_path)
    if image is None:
        raise ValueError("not a readable picture")
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    scale = MAX_SIDE / max(gray.shape)
    if scale < 1:
        gray = cv2.resize(gray, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)

    result = cv2.filter2D(
    gray, cv2.CV_64F, np.array(CONVOLUTION_KERNEL_BLURR))

    return result.var()


def is_blurry(image_path: str):
    assert Path(image_path).exists(), "Path does not exist"
    variance = var_of_picture(image_path)
    return True if variance <= BLUR_THRESHOLD else False


def show_progress(done: int, total: int, counts: dict):
    width = 30
    filled = width * done // total
    bar = "█" * filled + "░" * (width - filled)
    print(
        f"\r{bar} {done / total:4.0%}  {done}/{total}"
        f"  blurry: {counts['blurry']}  not blurry: {counts['not_blurry']}",
        end="", flush=True)


def check_folder(folder_path: str):
    """Move every picture in the folder into blurry/ or not_blurry/ inside it.

    Everything that is not a picture is skipped and listed at the end.
    """
    folder = Path(folder_path)
    assert folder.is_dir(), f"Not a folder: {folder_path}"

    counts = {"blurry": 0, "not_blurry": 0}
    skipped = []

    for category in counts:
        (folder / category).mkdir(exist_ok=True)

    paths = sorted(path for path in folder.iterdir() if path.name not in counts)

    for done, path in enumerate(paths, start=1):
        try:
            if not path.is_file():
                raise ValueError("not a file")
            category = "blurry" if is_blurry(str(path)) else "not_blurry"
            target = folder / category / path.name
            if target.exists():
                # moving would overwrite the other picture
                raise ValueError(f"already exists in {category}")
            shutil.move(path, target)
            counts[category] += 1
        except (ValueError, OSError, cv2.error) as error:
            skipped.append(f"{path.name} ({error})")

        show_progress(done, len(paths), counts)

    print(f"\nDone! {sum(counts.values())} pictures sorted, {len(skipped)} files skipped")
    for entry in skipped:
        print(f"  - {entry}")


if __name__ == "__main__":
    # aproximation of blur detection filter

    assert len(sys.argv) == 2, "Usage main.py <folder_dir>"
    folder_dir = sys.argv[1]
    check_folder(folder_dir)


