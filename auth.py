from flask import (
    Blueprint, render_template, request, redirect,
    url_for, flash, session, current_app
)
from urllib.parse import urlparse, urljoin
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired
from email.message import EmailMessage
from smtplib import SMTP, SMTP_SSL
import os
import ssl
import certifi
from html import escape

from extensions import db, bcrypt, oauth
from models import User

auth = Blueprint("auth", __name__)


def get_safe_next_url():
    """Only allow redirects back to this application."""
    target = request.values.get("next") or session.get("auth_next")

    if not target:
        return None

    host_url = urlparse(request.host_url)
    redirect_url = urlparse(urljoin(request.host_url, target))

    if redirect_url.scheme not in ("http", "https"):
        return None

    if redirect_url.netloc != host_url.netloc:
        return None

    return target


def _verification_serializer():
    return URLSafeTimedSerializer(
        current_app.config["SECRET_KEY"],
        salt="rabbit-hole-email-verification-v1"
    )


def _make_verification_token(user):
    return _verification_serializer().dumps({"user_id": user.id, "email": user.email})


def _send_verification_email(user):
    """Send a time-limited verification link. SMTP settings come from .env."""
    mail_server = os.getenv("MAIL_SERVER", "smtp.gmail.com")
    mail_port = int(os.getenv("MAIL_PORT", "587"))
    mail_username = os.getenv("MAIL_USERNAME")
    mail_password = os.getenv("MAIL_PASSWORD", "").replace(" ", "").strip()
    sender = os.getenv("MAIL_DEFAULT_SENDER") or mail_username

    if not all((mail_server, mail_username, mail_password, sender)):
        current_app.logger.warning(
            "Verification email not sent: MAIL_USERNAME, MAIL_PASSWORD and MAIL_DEFAULT_SENDER must be configured."
        )
        return False

    token = _make_verification_token(user)
    verification_url = url_for("auth.verify_email", token=token, _external=True)

    # Optional public base URL lets phone users open links through a deployed
    # domain or HTTPS tunnel instead of the computer-only localhost address.
    public_base_url = os.getenv("APP_BASE_URL", "").strip().rstrip("/")
    if public_base_url:
        parsed_link = urlparse(verification_url)
        verification_url = public_base_url + parsed_link.path
        if parsed_link.query:
            verification_url += "?" + parsed_link.query

    message = EmailMessage()
    message["Subject"] = "Verify your Rabbit Hole email address"
    message["From"] = sender
    message["To"] = user.email
    message.set_content(
        f"Hello {user.username},\n\n"
        "Thanks for creating a Rabbit Hole account. Please verify your email address "
        "by opening the link below within 60 minutes:\n\n"
        f"{verification_url}\n\n"
        "If you did not create this account, you can ignore this email.\n\n"
        "Rabbit Hole"
    )
    safe_username = escape(user.username or "there")
    safe_verification_url = escape(verification_url, quote=True)
    message.add_alternative(
        f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <meta name="x-apple-disable-message-reformatting">
  <title>Verify your Rabbit Hole email</title>
</head>
<body style="margin:0;padding:0;background-color:#f7f4ee;">
  <table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0"
         style="width:100%;background-color:#f7f4ee;border-collapse:collapse;">
    <tr>
      <td align="center" style="padding:28px 14px;">
        <table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0"
               style="width:100%;max-width:540px;background-color:#fffdfa;border:1px solid #e7dfd3;border-radius:16px;border-collapse:separate;">
          <tr>
            <td style="padding:32px 26px;font-family:Arial,Helvetica,sans-serif;color:#282722;">
              <p style="margin:0 0 24px;font-family:Georgia,serif;font-size:21px;font-weight:bold;">
                Rabbit<span style="color:#c3512e;">Hole</span>
              </p>
              <h1 style="margin:0 0 14px;font-family:Georgia,serif;font-size:27px;line-height:1.25;font-weight:600;color:#282722;">
                Verify your email
              </h1>
              <p style="margin:0 0 22px;font-size:15px;line-height:1.7;color:#625c53;">
                Hello {safe_username}, thanks for joining Rabbit Hole. Confirm that this email address belongs to you.
              </p>

              <!-- Table-based CTA is more reliable in Gmail, Outlook and Apple Mail. -->
              <table role="presentation" cellspacing="0" cellpadding="0" border="0"
                     style="margin:0 0 24px;border-collapse:separate;">
                <tr>
                  <td align="center" bgcolor="#29483e" style="border-radius:9px;">
                    <a href="{safe_verification_url}" target="_blank"
                       style="display:inline-block;padding:15px 24px;border:1px solid #29483e;border-radius:9px;background-color:#29483e;color:#ffffff;font-family:Arial,Helvetica,sans-serif;font-size:15px;font-weight:bold;line-height:20px;text-align:center;text-decoration:none;">
                      Verify email address
                    </a>
                  </td>
                </tr>
              </table>

              <p style="margin:0 0 8px;font-size:13px;line-height:1.6;color:#81796d;">
                This link expires in 60 minutes. If the button does not work, copy and paste this address into your browser:
              </p>
              <p style="margin:0 0 22px;font-size:13px;line-height:1.6;overflow-wrap:anywhere;word-break:break-word;">
                <a href="{safe_verification_url}" target="_blank"
                   style="color:#29483e;text-decoration:underline;overflow-wrap:anywhere;word-break:break-word;">
                  {safe_verification_url}
                </a>
              </p>
              <p style="margin:0;font-size:12px;line-height:1.6;color:#81796d;">
                If you did not create this account, you can ignore this email.
              </p>
            </td>
          </tr>
        </table>
      </td>
    </tr>
  </table>
</body>
</html>""",
        subtype="html"
    )

    # Use certifi explicitly because this Mac's default Python CA lookup did not trust Gmail.
    tls_context = ssl.create_default_context(cafile=certifi.where())

    try:
        if mail_port == 465:
            with SMTP_SSL(mail_server, mail_port, context=tls_context, timeout=20) as smtp:
                smtp.login(mail_username, mail_password)
                smtp.send_message(message)
        else:
            with SMTP(mail_server, mail_port, timeout=20) as smtp:
                smtp.ehlo()
                smtp.starttls(context=tls_context)
                smtp.ehlo()
                smtp.login(mail_username, mail_password)
                smtp.send_message(message)
        return True
    except Exception:
        current_app.logger.exception("Could not send Rabbit Hole verification email")
        return False


@auth.route("/register", methods=["GET", "POST"])
def register():
    next_url = get_safe_next_url()
    if next_url:
        session["auth_next"] = next_url

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not username or not email or not password or not confirm_password:
            flash("Please complete all fields.", "error")
            return redirect(url_for("auth.register", next=session.get("auth_next")))

        if password != confirm_password:
            flash("Passwords do not match.", "error")
            return redirect(url_for("auth.register", next=session.get("auth_next")))

        if User.query.filter_by(username=username).first():
            flash("This username is already taken.", "error")
            return redirect(url_for("auth.register", next=session.get("auth_next")))

        existing_email_user = User.query.filter_by(email=email).first()
        if existing_email_user:
            # Do not make users create duplicate accounts just to retry verification.
            if existing_email_user.password_hash and not existing_email_user.is_verified:
                if _send_verification_email(existing_email_user):
                    flash(
                        "This account already exists and is awaiting verification. "
                        "We've sent a fresh verification link; check your inbox and spam folder.",
                        "success"
                    )
                else:
                    flash(
                        "This account already exists but the verification email could not be sent. "
                        "Use the resend option on the login page.",
                        "warning"
                    )
            else:
                flash(
                    "An account with this email already exists. Please log in or use Google sign-in.",
                    "error"
                )
            return redirect(url_for("auth.login", next=session.get("auth_next")))

        password_hash = bcrypt.generate_password_hash(password, rounds=12).decode("utf-8")
        new_user = User(
            username=username,
            email=email,
            password_hash=password_hash,
            role="member",
            is_verified=False
        )
        db.session.add(new_user)
        db.session.commit()

        if _send_verification_email(new_user):
            flash("Account created. Check your inbox for a verification link. The link expires in 60 minutes.", "success")
        else:
            flash("Your account was created, but the verification email could not be sent. Configure the mail settings and use the resend option below.", "warning")

        return redirect(url_for("auth.login", next=session.get("auth_next")))

    return render_template("register.html")


@auth.route("/verify-email/<token>")
def verify_email(token):
    try:
        payload = _verification_serializer().loads(token, max_age=3600)
    except SignatureExpired:
        flash("That verification link has expired. Request a new one below.", "warning")
        return redirect(url_for("auth.login"))
    except BadSignature:
        flash("That verification link is invalid. Request a new one below.", "error")
        return redirect(url_for("auth.login"))

    user = db.session.get(User, payload.get("user_id"))
    if not user or user.email != payload.get("email"):
        flash("This verification link is no longer valid. Request a new one.", "error")
        return redirect(url_for("auth.login"))

    if not user.is_verified:
        user.is_verified = True
        db.session.commit()

    return render_template("verify_email.html", verified=True, username=user.username)


@auth.route("/resend-verification", methods=["POST"])
def resend_verification():
    email = request.form.get("email", "").strip().lower()
    if not email:
        flash("Enter the email address used to create your account.", "error")
        return redirect(url_for("auth.login"))

    user = User.query.filter_by(email=email).first()
    # Keep the response generic to avoid revealing whether an email is registered.
    if user and user.password_hash and not user.is_verified:
        if _send_verification_email(user):
            flash("If that account exists, a new verification link has been sent. Check your inbox.", "success")
        else:
            flash("The verification email could not be sent. Please check the mail configuration and try again.", "warning")
    else:
        flash("If that account exists and needs verification, a new link has been sent.", "success")

    return redirect(url_for("auth.login"))


@auth.route("/login", methods=["GET", "POST"])
def login():
    next_url = get_safe_next_url()
    if next_url:
        session["auth_next"] = next_url

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = User.query.filter_by(email=email).first()

        if user and user.password_hash and bcrypt.check_password_hash(user.password_hash, password):
            if not user.is_verified:
                flash("Please verify your email before logging in. You can request another link below.", "warning")
                return redirect(url_for("auth.login", next=session.get("auth_next")))

            destination = get_safe_next_url()
            session.clear()
            session["user"] = {"id": user.id, "username": user.username, "role": user.role}
            session["user_id"] = user.id
            flash("Welcome back!", "success")
            return redirect(destination or url_for("home"))

        flash("Invalid email or password.", "error")
        return redirect(url_for("auth.login", next=session.get("auth_next")))

    return render_template("login.html")


@auth.route("/google")
def google_login():
    next_url = get_safe_next_url()
    if next_url:
        session["auth_next"] = next_url
    redirect_uri = url_for("auth.google_callback", _external=True)
    return oauth.google.authorize_redirect(redirect_uri)


@auth.route("/google/callback")
def google_callback():
    token = oauth.google.authorize_access_token()
    user_info = token.get("userinfo")
    if not user_info:
        user_info = oauth.google.userinfo()

    email = user_info.get("email", "").strip().lower()
    email_verified = user_info.get("email_verified", False)
    if not email or not email_verified:
        flash("Google sign-in requires a verified email address.", "error")
        return redirect(url_for("auth.login"))

    user = User.query.filter_by(email=email).first()
    destination = get_safe_next_url()

    if not user:
        base_username = user_info.get("name") or email.split("@")[0]
        username = base_username
        counter = 1
        while User.query.filter_by(username=username).first():
            username = f"{base_username}{counter}"
            counter += 1
        user = User(
            username=username, email=email, password_hash=None,
            role="member", is_verified=True
        )
        db.session.add(user)
        db.session.commit()
    elif not user.is_verified:
        # Google has already confirmed ownership of this same email address.
        user.is_verified = True
        db.session.commit()

    session.clear()
    session["user"] = {
        "id": user.id, "username": user.username,
        "email": user.email, "role": user.role
    }
    session["user_id"] = user.id
    flash("Welcome to Rabbit Hole!", "success")
    return redirect(destination or url_for("home"))
