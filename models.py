from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = "users"

    user_id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    public_key = db.Column(db.String(255), nullable=True)

    sent_messages = db.relationship(
        "Message",
        foreign_keys="Message.sender",
        backref="sender_user",
        lazy=True
    )

    received_messages = db.relationship(
        "Message",
        foreign_keys="Message.receiver",
        backref="receiver_user",
        lazy=True
    )


class Message(db.Model):
    __tablename__ = "messages"

    mid = db.Column(db.Integer, primary_key=True)

    sender = db.Column(
        db.Integer,
        db.ForeignKey("users.user_id"),
        nullable=False
    )

    receiver = db.Column(
        db.Integer,
        db.ForeignKey("users.user_id"),
        nullable=False
    )

    message = db.Column(db.Text, nullable=False)
    nonce = db.Column(db.String(255), nullable=False)

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False
    )