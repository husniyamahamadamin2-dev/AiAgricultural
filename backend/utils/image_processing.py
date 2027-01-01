from io import BytesIO

from PIL import Image, UnidentifiedImageError


class InvalidImageError(ValueError):
    pass


def prepare_image(image_bytes, size):
    try:
        with Image.open(BytesIO(image_bytes)) as image:
            image = image.convert("RGB").resize(size)
            return image
    except (UnidentifiedImageError, OSError) as exc:
        raise InvalidImageError("The uploaded file is not a valid image.") from exc
