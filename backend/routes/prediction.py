from flask import Blueprint, current_app, jsonify, request, session
from werkzeug.utils import secure_filename

from backend.database.db import db
from backend.database.models import PredictionRecord
from backend.routes.auth import login_required
from backend.utils.image_processing import InvalidImageError
from backend.utils.predictions import ModelUnavailableError, predict_image


prediction_bp = Blueprint("prediction", __name__, url_prefix="/api/predictions")


@prediction_bp.post("")
@login_required
def create_prediction():
    image = request.files.get("image")
    if image is None or not image.filename:
        return jsonify({"error": "Choose an image to analyze."}), 400

    image_bytes = image.read()
    if not image_bytes:
        return jsonify({"error": "The uploaded image is empty."}), 400

    try:
        result, confidence = predict_image(image_bytes)
    except InvalidImageError as exc:
        return jsonify({"error": str(exc)}), 400
    except ModelUnavailableError as exc:
        current_app.logger.error("Prediction model unavailable: %s", exc)
        return jsonify({"error": str(exc)}), 503

    record = PredictionRecord(
        farmer_id=session["farmer_id"],
        image_name=secure_filename(image.filename) or "uploaded-image",
        result=result,
        confidence=confidence,
    )
    db.session.add(record)
    db.session.commit()
    return jsonify({"prediction": record.to_dict()}), 201
