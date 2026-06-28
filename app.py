from flask import Flask, render_template, request,redirect,url_for
from models import db,User, Message
from flask import session
from flask_socketio import SocketIO, emit

app = Flask(__name__)
app.secret_key = "your-secret-key"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///chat.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

socketio = SocketIO(app)


with app.app_context():
    db.create_all()


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        

        user = User.query.filter_by(
            username=username,
            password=password
        ).first()

        if user:
            session["user_id"] = user.user_id
            return redirect(url_for("users"))

        return render_template(
            "login.html",
            message="Invalid credentials"
        )

    return render_template("login.html")

@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        username = request.form["username"]
        password1 = request.form["password1"]
        password2 = request.form["password2"]
        public_key = request.form["public_key"]
        print(public_key)
        if password1 != password2:
            return render_template(
                "signup.html",
                message="Passwords do not match"
            )

        user = User(username=username, password=password1,public_key=public_key)

        db.session.add(user)
        db.session.commit()

        return render_template("login.html",Message = f"User {username} created successfully")

    return render_template("signup.html")

@app.route("/users")
def users():
    current_user_id = session["user_id"]

    users = User.query.filter(
        User.user_id != current_user_id
    ).all()

    return render_template(
        "users.html",
        users=users
    )

@app.route("/chat/<int:user_id>", methods=["GET", "POST"])
def chat(user_id):
    current_user = session["user_id"]

    if request.method == "POST":
        text = request.form["message"]
        nonce = request.form["nonce"]

        msg = Message(
            sender=current_user,
            receiver=user_id,
            message=text,
            nonce = nonce,
        )

        db.session.add(msg)
        db.session.commit()

    messages = Message.query.filter(
        ((Message.sender == current_user) &
         (Message.receiver == user_id))
        |
        ((Message.sender == user_id) &
         (Message.receiver == current_user))
    ).order_by(Message.created_at).all()

    other_user = User.query.get(user_id)

    return render_template(
        "chat.html",
        messages=messages,
        other_user=other_user
    )

@app.route("/clear_chat/<int:user_id>", methods=["POST"])
def clear_chat(user_id):
    current_user = session["user_id"]

    Message.query.filter(
        ((Message.sender == current_user) &
         (Message.receiver == user_id))
        |
        ((Message.sender == user_id) &
         (Message.receiver == current_user))
    ).delete()

    db.session.commit()

    return redirect(url_for("chat", user_id=user_id))

@socketio.on("send_message")
def handle_message(data):
    sender = data["sender"]
    receiver = data["receiver"]
    text = data["message"]
    nonce = data["nonce"]

    print(text,f'your message{sender}')
    msg = Message(
        sender=sender,
        receiver=receiver,
        message=text,
        nonce=nonce
    )

    db.session.add(msg)
    db.session.commit()

    emit(
        "new_message",
        {
            "sender": sender,
            "receiver": receiver,
            "message": text,
            "nonce": nonce
        },
        broadcast=True
    )
if __name__ == "__main__":
    socketio.run(app,host="0.0.0.0", debug=True)
    # socketio.run(app, debug=True)