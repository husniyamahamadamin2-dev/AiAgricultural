from flask import Blueprint, jsonify, session

from backend.database.db import db
from backend.database.models import Farmer, PredictionRecord
from backend.routes.auth import login_required


farmer_bp = Blueprint("farmer", __name__, url_prefix="/api")


@farmer_bp.get("/dashboard")
@login_required
def dashboard():
    farmer_id = session["farmer_id"]
    farmer = db.session.get(Farmer, farmer_id)
    predictions = (
        PredictionRecord.query.filter_by(farmer_id=farmer_id)
        .order_by(PredictionRecord.created_at.desc())
        .limit(5)
        .all()
    )
    return jsonify(
        {
            "farmer": farmer.to_dict(),
            "total_predictions": PredictionRecord.query.filter_by(
                farmer_id=farmer_id
            ).count(),
            "recent_predictions": [item.to_dict() for item in predictions],
        }
    )


@farmer_bp.get("/history")
@login_required
def history():
    predictions = (
        PredictionRecord.query.filter_by(farmer_id=session["farmer_id"])
        .order_by(PredictionRecord.created_at.desc())
        .all()
    )
    return jsonify({"predictions": [item.to_dict() for item in predictions]})
