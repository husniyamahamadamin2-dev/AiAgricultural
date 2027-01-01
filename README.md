# AI Agriculture

A starter web application for crop-leaf disease classification. It includes farmer registration and login, a prediction-history dashboard, and a TensorFlow training script. The application does not include a pretrained model or sample dataset; predictions become available after you train a model using your own class-organized images.

## Requirements

- Python 3.10–3.12
- pip
- A compatible TensorFlow installation for your operating system and Python version

## Setup

From the project root, create and activate a virtual environment, then install dependencies:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env` and replace `SECRET_KEY` with a long, random value. For example, generate one with:

```powershell
py -c "import secrets; print(secrets.token_hex(32))"
```

Set `SECRET_KEY` in `.env` to the generated value. Start the application from the project root:

```powershell
py -m backend.app
```

Open <http://localhost:5000>. The SQLite database is created at `backend/agriculture.db` on first start. Uploaded image contents are processed in memory and are not retained; prediction records store the sanitized file name, result, confidence, and time.

## Train the classifier

Put images into one subdirectory per class in both `dataset/train` and `dataset/validation`. Folder names become prediction labels; for example:

```text
dataset/
  train/
    tomato_healthy/
    tomato_leaf_blight/
  validation/
    tomato_healthy/
    tomato_leaf_blight/
```

Then run from the project root:

```powershell
py -m backend.models.train_model
```

Training writes `backend/models/disease_model.h5` and `backend/models/class_names.json`. Keep the class directories consistent between the training and validation sets. Organize the optional test set similarly; it is reserved for future evaluation and is not used during training.

## API overview

- `POST /api/auth/register`, `POST /api/auth/login`, `POST /api/auth/logout`, `GET /api/auth/me`
- `GET /api/dashboard`, `GET /api/history`
- `POST /api/predictions` with a multipart form field named `image`

Authentication uses Flask's signed session cookie. The prediction endpoint requires login and accepts images up to 10 MB.
