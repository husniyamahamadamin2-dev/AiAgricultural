from datetime import datetime, timezone

from werkzeug.security import check_password_hash, generate_password_hash

from .db import db


class Farmer(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    predictions = db.relationship(
        "PredictionRecord", backref="farmer", cascade="all, delete-orphan"
    )

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        return {"id": self.id, "name": self.name, "email": self.email}


class PredictionRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    farmer_id = db.Column(db.Integer, db.ForeignKey("farmer.id"), nullable=False)
    image_name = db.Column(db.String(255), nullable=False)
    result = db.Column(db.String(255), nullable=False)
    confidence = db.Column(db.Float, nullable=False)
    created_at = db.Column(
        db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc)
    )

    def to_dict(self):
        return {
            "id": self.id,
            "image_name": self.image_name,
            "result": self.result,
            "confidence": self.confidence,
            "created_at": self.created_at.isoformat(),
        }
