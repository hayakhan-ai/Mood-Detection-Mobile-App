# Flask backend

Use 64-bit Python 3.12 with the pinned TensorFlow 2.16.1 dependency. From the repository root, create and activate an environment, install the backend dependencies, then start the module from the backend directory:

```powershell
py -3.12 -m venv backend\.venv
backend\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r backend\requirements.txt
cd backend
python -m api.app
```

The server listens on `0.0.0.0:5000`.

## Endpoints

- `POST /emotion/predict` accepts an image in multipart form field `image` and returns one of the seven FER2013 labels.

The prediction API detects the largest frontal face and crops it before
classifying. Install requirements again after pulling changes so OpenCV is
available:

```powershell
python -m pip install -r requirements.txt
```

## Retrain and evaluate the custom CNN

From the repository root with the backend virtual environment active:

```powershell
python backend\training\train_emotion_model.py
```

To get held-out test metrics for the currently installed model without
retraining, add `--evaluate-only` to that command.

For the phone-photo mismatch, collect labeled, consented photos from the same
camera conditions as the app and keep a separate test set. Training and
evaluation run the same face detection and crop used by the API. The folder
must contain all seven class names under both `train` and `test`:

```text
backend/dataset/real_world/
  train/angry/ ... train/disgust/ ... train/fear/ ... train/happy/ ...
  validation/angry/ ... validation/disgust/ ... validation/fear/ ... validation/happy/ ...
  train/neutral/ ... train/sad/ ... train/surprise/ ...
  validation/neutral/ ... validation/sad/ ... validation/surprise/ ...
  test/angry/ ... test/disgust/ ... test/fear/ ... test/happy/ ...
  test/neutral/ ... test/sad/ ... test/surprise/ ...
```

Keep photos from the same recording session together in one split so near-
identical frames cannot appear in both. Then fine-tune the existing custom CNN
on that dataset and evaluate it with:

```powershell
python backend\training\train_emotion_model.py `
  --dataset-dir backend\dataset\real_world `
  --validation-dir backend\dataset\real_world\validation
```

Keep photos from the same recording session in only one of train, validation,
or test. This avoids near-identical frames crossing splits.

By default, the script creates a stratified validation split from
`dataset/fer2013/train`, trains a candidate, and reports per-class precision,
recall, F1, and a confusion matrix. It compares candidates using validation
macro-F1 and, unless `--from-scratch` is selected, promotes a candidate only if
that score improves over the existing model. `--from-scratch` intentionally
trains and promotes a fresh candidate without that comparison. The
`dataset/fer2013/test` folder is used for final reporting and should not guide
training choices. When a model is promoted, the previous weights are backed up.

The latest reported cleaned FER2013 test result for the current model was
55.26% accuracy and 49.08% macro-F1, below the 70% goal. FER2013 scores do not
guarantee accuracy on personal phone photos. If the model still confuses
expressions, collect consented, correctly labeled photos under the lighting
and camera conditions where the app will be used, then evaluate them as a
separate, identity-disjoint real-world set. Do not use that evaluation set to
select training settings or claim mood/health prediction.
