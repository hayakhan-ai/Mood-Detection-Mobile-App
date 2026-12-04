"""Train and evaluate the custom FER2013 expression CNN.

Run from any directory with the backend environment active:
    python backend/training/train_emotion_model.py

The original model is only replaced when the candidate improves validation
macro F1. The test folder is reserved for final evaluation after model selection.
"""

import argparse
from collections import Counter
from pathlib import Path
import random
import shutil

import numpy as np
import tensorflow as tf


ROOT = Path(__file__).resolve().parents[2]
import sys

sys.path.insert(0, str(ROOT / "backend"))
from api.face_preprocessing import largest_face_crop


DATA_DIR = ROOT / "backend" / "dataset" / "fer2013"
TRAIN_DIR = DATA_DIR / "train"
TEST_DIR = DATA_DIR / "test"
MODEL_PATH = ROOT / "backend" / "models" / "emotion_model.h5"
CANDIDATE_PATH = ROOT / "backend" / "models" / "emotion_model_candidate.keras"
CANDIDATE_WEIGHTS_PATH = ROOT / "backend" / "models" / "emotion_model_candidate.weights.h5"
BACKUP_PATH = ROOT / "backend" / "models" / "emotion_model_before_tuning.h5"
BATCH_SIZE = 64
IMAGE_SIZE = (48, 48)
VALIDATION_FRACTION = 0.15
SEED = 42
SUPPORTED_SUFFIXES = {".jpg", ".jpeg", ".png", ".bmp"}

random.seed(SEED)
np.random.seed(SEED)
tf.keras.utils.set_random_seed(SEED)


def image_files(directory: Path) -> list[Path]:
    return sorted(path for path in directory.iterdir() if path.suffix.lower() in SUPPORTED_SUFFIXES)


def stratified_split(class_names: list[str], validation_dir: Path | None = None):
    train_samples: list[tuple[str, int]] = []
    validation_samples: list[tuple[str, int]] = []
    train_counts: Counter[int] = Counter()

    for class_index, class_name in enumerate(class_names):
        files = image_files(TRAIN_DIR / class_name)
        if len(files) < 2:
            raise ValueError(f"Not enough training images for class '{class_name}'.")
        if validation_dir is None:
            random.Random(SEED + class_index).shuffle(files)
            validation_count = max(1, round(len(files) * VALIDATION_FRACTION))
            validation_files = files[:validation_count]
            training_files = files[validation_count:]
        else:
            training_files = files
            validation_files = image_files(validation_dir / class_name)
            if not validation_files:
                raise ValueError(f"No validation images found for class '{class_name}'.")
        train_counts[class_index] = len(training_files)
        train_samples.extend((str(path), class_index) for path in training_files)
        validation_samples.extend((str(path), class_index) for path in validation_files)

        if not image_files(TEST_DIR / class_name):
            raise ValueError(f"No held-out test images found for class '{class_name}'.")

    random.Random(SEED).shuffle(train_samples)
    return train_samples, validation_samples, train_counts


def make_dataset(
    samples: list[tuple[str, int]], *, shuffle: bool, detect_faces: bool = False
) -> tf.data.Dataset:
    paths, labels = zip(*samples)
    dataset = tf.data.Dataset.from_tensor_slices((list(paths), list(labels)))

    def load_image(path, label):
        if detect_faces:
            def load_and_crop(image_path):
                from PIL import Image, ImageOps

                path_string = image_path.numpy().decode("utf-8")
                with Image.open(path_string) as source:
                    gray_array = np.asarray(
                        ImageOps.exif_transpose(source).convert("L")
                    )
                # FER2013 images are already tightly cropped to 48x48 faces.
                # Haar detection is unreliable at that resolution, and cropping
                # only some images would make preprocessing inconsistent.
                if gray_array.shape[:2] == IMAGE_SIZE:
                    crop = gray_array
                else:
                    crop = largest_face_crop(gray_array)
                    # Keep the source image when detection fails (for example,
                    # for low-resolution or non-frontal custom images).
                    if crop is None:
                        crop = gray_array
                return crop[..., np.newaxis]

            image = tf.py_function(load_and_crop, [path], Tout=tf.uint8)
            image.set_shape((None, None, 1))
        else:
            contents = tf.io.read_file(path)
            image = tf.io.decode_image(contents, channels=1, expand_animations=False)
            image.set_shape((None, None, 1))
        image = tf.image.resize(image, IMAGE_SIZE, method="bilinear")
        image = tf.cast(image, tf.float32) / 255.0
        return image, label

    dataset = dataset.map(load_image, num_parallel_calls=tf.data.AUTOTUNE).cache()
    if shuffle:
        dataset = dataset.shuffle(len(samples), seed=SEED, reshuffle_each_iteration=True)
    return dataset.batch(BATCH_SIZE).prefetch(tf.data.AUTOTUNE)


def build_model(num_classes: int, initial_model_path: Path | None = None) -> tf.keras.Model:
    regularizer = tf.keras.regularizers.l2(1e-4)
    inputs = tf.keras.Input(shape=(*IMAGE_SIZE, 1), name="face")
    augmentation = tf.keras.Sequential(
        [
            tf.keras.layers.RandomFlip("horizontal"),
            tf.keras.layers.RandomRotation(0.04),
            tf.keras.layers.RandomTranslation(0.05, 0.05),
            tf.keras.layers.RandomZoom(0.08),
            tf.keras.layers.RandomContrast(0.1),
        ],
        name="training_augmentation",
    )

    if initial_model_path is not None and initial_model_path.is_file():
        initial_model = tf.keras.models.load_model(initial_model_path, compile=False)
        if initial_model.input_shape[1:] == (*IMAGE_SIZE, 1) and initial_model.output_shape[-1] == num_classes:
            outputs = initial_model(augmentation(inputs))
            model = tf.keras.Model(inputs, outputs, name="moodlens_finetuned_expression_cnn")
            model.compile(
                optimizer=tf.keras.optimizers.Adam(learning_rate=1e-4),
                loss="sparse_categorical_crossentropy",
                metrics=["accuracy"],
            )
            return model

    x = augmentation(inputs)

    for filters, dropout_rate in ((32, 0.12), (64, 0.18), (128, 0.24)):
        for _ in range(2):
            x = tf.keras.layers.Conv2D(
                filters,
                3,
                padding="same",
                use_bias=False,
                kernel_regularizer=regularizer,
            )(x)
            x = tf.keras.layers.BatchNormalization()(x)
            x = tf.keras.layers.Activation("relu")(x)
        x = tf.keras.layers.MaxPooling2D(pool_size=2)(x)
        x = tf.keras.layers.Dropout(dropout_rate)(x)

    x = tf.keras.layers.GlobalAveragePooling2D()(x)
    x = tf.keras.layers.Dense(128, activation="relu", kernel_regularizer=regularizer)(x)
    x = tf.keras.layers.Dropout(0.4)(x)
    outputs = tf.keras.layers.Dense(num_classes, activation="softmax", name="expression")(x)
    model = tf.keras.Model(inputs, outputs, name="moodlens_expression_cnn")
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=1e-3),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )
    return model


def predict_labels(model: tf.keras.Model, dataset: tf.data.Dataset):
    labels = np.concatenate([batch_labels.numpy() for _, batch_labels in dataset])
    probabilities = model.predict(dataset, verbose=0)
    return labels, probabilities


def report_metrics(name: str, labels: np.ndarray, probabilities: np.ndarray, class_names: list[str]):
    predictions = np.argmax(probabilities, axis=1)
    matrix = np.zeros((len(class_names), len(class_names)), dtype=np.int64)
    np.add.at(matrix, (labels, predictions), 1)

    per_class_f1 = []
    print(f"\n{name} results")
    for index, label in enumerate(class_names):
        true_positive = int(matrix[index, index])
        precision = true_positive / max(1, int(matrix[:, index].sum()))
        recall = true_positive / max(1, int(matrix[index, :].sum()))
        f1 = 2 * precision * recall / max(1e-12, precision + recall)
        per_class_f1.append(f1)
        print(f"  {label:>8}: precision={precision:.3f} recall={recall:.3f} F1={f1:.3f}")

    accuracy = float(np.mean(predictions == labels))
    macro_f1 = float(np.mean(per_class_f1))
    print(f"  accuracy={accuracy:.4f} macro_F1={macro_f1:.4f}")
    print("  confusion matrix (rows=actual, columns=predicted):")
    print(matrix)
    return {"accuracy": accuracy, "macro_f1": macro_f1}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--evaluate-only",
        action="store_true",
        help="Report held-out test metrics for the current model without training.",
    )
    parser.add_argument(
        "--from-scratch",
        action="store_true",
        help="Train a new model without loading the existing model weights.",
    )
    parser.add_argument(
        "--dataset-dir",
        type=Path,
        default=DATA_DIR,
        help="Dataset root with train/<class> and test/<class> folders.",
    )
    parser.add_argument(
        "--validation-dir",
        type=Path,
        help="Optional separate validation root with one folder per class.",
    )
    args = parser.parse_args()
    if args.evaluate_only and args.from_scratch:
        parser.error("--from-scratch cannot be combined with --evaluate-only")

    global TRAIN_DIR, TEST_DIR
    dataset_dir = args.dataset_dir.resolve()
    TRAIN_DIR = dataset_dir / "train"
    TEST_DIR = dataset_dir / "test"
    validation_dir = args.validation_dir.resolve() if args.validation_dir else None
    detect_faces = dataset_dir != DATA_DIR.resolve()

    if not TRAIN_DIR.is_dir() or not TEST_DIR.is_dir():
        raise FileNotFoundError(f"Expected FER2013 train/test folders under {DATA_DIR}")

    class_names = sorted(path.name for path in TRAIN_DIR.iterdir() if path.is_dir())
    test_class_names = sorted(path.name for path in TEST_DIR.iterdir() if path.is_dir())
    if class_names != test_class_names:
        raise ValueError(f"Train/test classes differ: {class_names} vs {test_class_names}")
    if validation_dir is not None:
        validation_class_names = sorted(
            path.name for path in validation_dir.iterdir() if path.is_dir()
        )
        if class_names != validation_class_names:
            raise ValueError(
                f"Train/validation classes differ: {class_names} vs {validation_class_names}"
            )
    expected_order = ["angry", "disgust", "fear", "happy", "neutral", "sad", "surprise"]
    if class_names != expected_order:
        raise ValueError(f"Unexpected class ordering: {class_names}; expected {expected_order}")

    train_samples, validation_samples, train_counts = stratified_split(
        class_names, validation_dir
    )
    train_ds = make_dataset(train_samples, shuffle=True, detect_faces=detect_faces)
    validation_ds = make_dataset(validation_samples, shuffle=False, detect_faces=detect_faces)
    test_samples = [
        (str(path), index)
        for index, class_name in enumerate(class_names)
        for path in image_files(TEST_DIR / class_name)
    ]
    test_ds = make_dataset(test_samples, shuffle=False, detect_faces=detect_faces)
    total_training = sum(train_counts.values())
    class_weights = {
        class_index: total_training / (len(class_names) * count)
        for class_index, count in train_counts.items()
    }

    print(f"Training images: {len(train_samples)}; validation images: {len(validation_samples)}")
    print(f"Held-out test images: {len(test_samples)}; classes: {class_names}")
    print(f"Class weights: {class_weights}")

    baseline_metrics = None
    if args.evaluate_only:
        if not MODEL_PATH.is_file():
            raise FileNotFoundError(f"Current model not found at {MODEL_PATH}")
        current_model = tf.keras.models.load_model(MODEL_PATH, compile=False)
        test_labels, test_probabilities = predict_labels(current_model, test_ds)
        report_metrics(
            "Current model on held-out test set",
            test_labels,
            test_probabilities,
            class_names,
        )
        return

    if MODEL_PATH.is_file() and not args.from_scratch:
        baseline = tf.keras.models.load_model(MODEL_PATH, compile=False)
        validation_labels, baseline_probabilities = predict_labels(baseline, validation_ds)
        baseline_metrics = report_metrics("Existing model on validation split", validation_labels, baseline_probabilities, class_names)
        del baseline

    initial_model_path = None if args.from_scratch else MODEL_PATH
    candidate = build_model(len(class_names), initial_model_path)
    callbacks = [
        tf.keras.callbacks.ModelCheckpoint(
            str(CANDIDATE_WEIGHTS_PATH),
            monitor="val_loss",
            save_best_only=True,
            save_weights_only=True,
            verbose=1,
        ),
        tf.keras.callbacks.EarlyStopping(
            monitor="val_loss",
            patience=8,
            restore_best_weights=True,
            verbose=1,
        ),
        tf.keras.callbacks.ReduceLROnPlateau(
            monitor="val_loss",
            factor=0.5,
            patience=3,
            min_lr=1e-5,
            verbose=1,
        ),
    ]
    candidate.fit(
        train_ds,
        validation_data=validation_ds,
        epochs=60,
        shuffle=False,
        class_weight=class_weights,
        callbacks=callbacks,
    )

    validation_labels, candidate_probabilities = predict_labels(candidate, validation_ds)
    candidate_metrics = report_metrics("Candidate model on validation split", validation_labels, candidate_probabilities, class_names)
    candidate.save(CANDIDATE_PATH)

    should_promote = (
        args.from_scratch
        or baseline_metrics is None
        or candidate_metrics["macro_f1"] > baseline_metrics["macro_f1"]
    )
    if should_promote:
        if not BACKUP_PATH.exists():
            shutil.copy2(MODEL_PATH, BACKUP_PATH)
        candidate.save(MODEL_PATH)
        print(f"\nPromoted candidate: {MODEL_PATH}")
        print(f"Original weights backed up at: {BACKUP_PATH}")
        selected_model = candidate
    else:
        print("\nKept the existing model: candidate did not improve validation macro F1.")
        print(f"Candidate retained for review at: {CANDIDATE_PATH}")
        selected_model = tf.keras.models.load_model(MODEL_PATH, compile=False) if MODEL_PATH.is_file() else candidate

    test_labels, test_probabilities = predict_labels(selected_model, test_ds)
    report_metrics("Selected model on untouched test folder", test_labels, test_probabilities, class_names)


if __name__ == "__main__":
    main()
