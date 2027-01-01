import json
from functools import lru_cache

import numpy as np

from backend.config import Config
from backend.utils.image_processing import prepare_image


class ModelUnavailableError(RuntimeError):
    pass


@lru_cache(maxsize=1)
def _load_model():
    if not Config.MODEL_PATH.is_file() or not Config.CLASS_NAMES_PATH.is_file():
        raise ModelUnavailableError(
            "The disease model is not ready. Train it with backend/models/train_model.py."
        )

    try:
        from tensorflow.keras.models import load_model

        model = load_model(Config.MODEL_PATH)
        with Config.CLASS_NAMES_PATH.open(encoding="utf-8") as labels_file:
            class_names = json.load(labels_file)
    except (ImportError, OSError, ValueError, json.JSONDecodeError) as exc:
        raise ModelUnavailableError("The disease model could not be loaded.") from exc

    if not isinstance(class_names, list) or not class_names:
        raise ModelUnavailableError("The model class names file is invalid.")
    return model, class_names


def predict_image(image_bytes):
    model, class_names = _load_model()
    input_size = model.input_shape[1:3]
    image = prepare_image(image_bytes, (input_size[1], input_size[0]))
    pixels = np.asarray(image, dtype=np.float32)
    probabilities = np.asarray(model.predict(np.expand_dims(pixels, axis=0), verbose=0))[0]

    if probabilities.ndim != 1 or len(probabilities) != len(class_names):
        raise ModelUnavailableError("The model output does not match its class names.")

    index = int(np.argmax(probabilities))
    return class_names[index], float(probabilities[index])
