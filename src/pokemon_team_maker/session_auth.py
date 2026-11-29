from functools import wraps

from flask import session, redirect, url_for, current_app



def login_user(user_id: int) -> None:
    session.clear()
    session["user_id"] = user_id

def logout_user() -> None:
    session.clear()

def login_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        user_id = session.get("user_id")
        if user_id is None:
            logout_user()
            return redirect(url_for("main.get_login"))

        # future proofing for delete account
        SessionLocal = current_app.extensions["session_factory"]
        user_dao = current_app.extensions["daos"]["user_dao"]

        with SessionLocal() as db_session:
            user = user_dao.get_by_id(db_session, user_id)

        if user is None:
            logout_user()
            return redirect(url_for("main.get_login"))

        kwargs["current_user"] = user
        return func(*args, **kwargs)
    return wrapper