from functools import wraps

from flask import session, redirect, url_for


def login_user(user_id: int) -> None:
    session.clear()
    session["user_id"] = user_id

def logout_user() -> None:
    session.clear()

def login_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        if session.get("user_id") is None:
            return redirect(url_for("main.get_login"))
        return func(*args, **kwargs)
    return wrapper
