# MoodLens

A Flutter app and Flask backend for estimating facial expression from a photo.

## Backend setup (Windows)

Use 64-bit Python 3.12. TensorFlow 2.16.1 supports Python 3.9–3.12; the default Python 3.14 is too new for this project’s TensorFlow pin.

From the repository root:

```powershell
py -3.12 -m venv backend\.venv
backend\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r backend\requirements.txt
cd backend
python -m api.app
```

The server listens on port 5000. The app uses `/emotion/predict` with the photo sent in the multipart form field `image`.

## Flutter setup

Requires Flutter with Dart 3.2 or later. From `flutter_app`, resolve packages and run on the Android emulator:

```powershell
cd flutter_app
flutter pub get
flutter run
```

The configured API address `http://10.0.2.2:5000` is for the Android emulator. For a physical phone, change `ApiService.baseUrl` in `lib/services/api_services.dart` to the computer’s LAN IP and allow port 5000 through its firewall. iOS simulator/device users should set the base URL to the reachable host address for their setup.

The Android app is configured for the local HTTP backend and uses the MoodLens launcher icon. For iOS, add `NSCameraUsageDescription` and `NSPhotoLibraryUsageDescription` entries to `ios/Runner/Info.plist` before using image capture and selection.

Emotion prediction uses the included FER2013 image model and expects a clear face photo. It estimates one of seven expressions: Angry, Disgust, Fear, Happy, Neutral, Sad, or Surprise. Predictions can be wrong and should not be treated as a measure of a person's actual feelings.

## Model status

The current custom CNN scored **55.26% accuracy** and **49.08% macro-F1** on the cleaned FER2013 test folder in the latest reported evaluation. That is below the desired 70% target, and FER2013 scores do not establish accuracy on photos from a phone camera. Treat the output as an experimental facial-expression estimate, not a mood or health assessment. Keep a separate, identity-disjoint set of consented phone photos for product evaluation before claiming a real-world accuracy level.

To evaluate the installed model or train a candidate, see [backend/README.md](backend/README.md). Training can take a long time on a CPU.
