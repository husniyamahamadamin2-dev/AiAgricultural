import json
from pathlib import Path

from tensorflow.keras import Sequential
from tensorflow.keras.layers import (
    Conv2D,
    Dense,
    Dropout,
    Flatten,
    MaxPooling2D,
    Rescaling,
)
from tensorflow.keras.preprocessing.image import ImageDataGenerator


BASE_DIR = Path(__file__).resolve().parents[2]
DATASET_DIR = BASE_DIR / "dataset"
MODEL_PATH = Path(__file__).resolve().parent / "disease_model.h5"
CLASS_NAMES_PATH = Path(__file__).resolve().parent / "class_names.json"
IMAGE_SIZE = (128, 128)
BATCH_SIZE = 32


def main():
    train_dir = DATASET_DIR / "train"
    validation_dir = DATASET_DIR / "validation"
    if not train_dir.is_dir() or not validation_dir.is_dir():
        raise SystemExit(
            "Expected class-organized images in dataset/train and dataset/validation."
        )

    data_generator = ImageDataGenerator()
    train_data = data_generator.flow_from_directory(
        train_dir,
        target_size=IMAGE_SIZE,
        batch_size=BATCH_SIZE,
        class_mode="categorical",
    )
    validation_data = data_generator.flow_from_directory(
        validation_dir,
        target_size=IMAGE_SIZE,
        batch_size=BATCH_SIZE,
        class_mode="categorical",
        shuffle=False,
    )

    if train_data.class_indices != validation_data.class_indices:
        raise SystemExit("Training and validation folders must contain the same classes.")

    model = Sequential(
        [
            Rescaling(1.0 / 255, input_shape=(*IMAGE_SIZE, 3)),
            Conv2D(32, 3, activation="relu"),
            MaxPooling2D(),
            Conv2D(64, 3, activation="relu"),
            MaxPooling2D(),
            Conv2D(128, 3, activation="relu"),
            MaxPooling2D(),
            Flatten(),
            Dropout(0.3),
            Dense(128, activation="relu"),
            Dense(len(train_data.class_indices), activation="softmax"),
        ]
    )
    model.compile(
        optimizer="adam", loss="categorical_crossentropy", metrics=["accuracy"]
    )
    model.fit(train_data, validation_data=validation_data, epochs=10)
    model.save(MODEL_PATH)

    class_names = [
        name
        for name, _index in sorted(
            train_data.class_indices.items(), key=lambda item: item[1]
        )
    ]
    with CLASS_NAMES_PATH.open("w", encoding="utf-8") as labels_file:
        json.dump(class_names, labels_file, indent=2)
    print(f"Saved model to {MODEL_PATH}")
    print(f"Saved class names to {CLASS_NAMES_PATH}")


if __name__ == "__main__":
    main()
