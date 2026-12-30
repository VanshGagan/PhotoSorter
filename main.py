from pathlib import Path

import cv2
import numpy as np

# Below this variance a photo counts as blurry.
# Only valid if the image is first scaled down so its longest side is 512 px.
BLUR_THRESHOLD = 100

CONVOLUTION_KERNEL_BLURR = [
        [0,  1, 0],
        [1, -4, 1],
        [0,  1, 0]
    ]



def var_of_picture(image_path: str):
    assert Path(image_path).exists(), "Path does not exist"

    image = cv2.imread(image_path)
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    result = cv2.filter2D(
    gray, cv2.CV_64F, np.array(CONVOLUTION_KERNEL_BLURR))

    return result.var()


def check_if_picture_is_blurry(image_path: str):
    assert Path(image_path).exists(), "Path does not exist"
    variance = var_of_picture(image_path)
    return True if variance <= BLUR_THRESHOLD else False


if __name__ == "__main__":
    # aproximation of blur detection filter

    path_blurry = "data/test_images/blurry.jpg"
    path_normal = "data/test_images/normal.jpg"

    print(check_if_picture_is_blurry(path_blurry))
    print(check_if_picture_is_blurry(path_normal))


