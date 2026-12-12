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
import time
import certifi
import requests
from html import escape

from extensions import db, bcrypt, oauth
from models import (
    User, Journey, JourneyStep, Annotation, SavedArticle,
    TopicVisit, ArticleVisit, SearchHistory
)

auth = Blueprint("auth", __name__)

# bcrypt cost factor: 12 means 2^12 = 4096 key-expansion rounds.
BCRYPT_ROUNDS = 12

PASSWORD_MIN_LENGTH = 8
# bcrypt only uses the first 72 bytes of a password, so longer ones are refused
# instead of being silently truncated.
PASSWORD_MAX_BYTES = 72

# Brute-force protection: after 5 failed logins for the same e-mail from the
# same address, further attempts are refused for 5 minutes.
MAX_FAILED_LOGINS = 5
LOGIN_LOCKOUT_SECONDS = 300
_failed_logins = {}

# Comparing against a dummy hash when the e-mail does not exist makes a failed
# login take the same time either way, so response timing does not reveal
# which e-mail addresses are registered.
_DUMMY_PASSWORD_HASH = None


def _hash_password(password):
    return bcrypt.generate_password_hash(
        password, rounds=BCRYPT_ROUNDS
    ).decode("utf-8")


def _password_problem(password):
    """Return an error message if the password is too weak, otherwise None."""
    if len(password) < PASSWORD_MIN_LENGTH:
        return f"Password must be at least {PASSWORD_MIN_LENGTH} characters long."
    if len(password.encode("utf-8")) > PASSWORD_MAX_BYTES:
        return "Password is too long (maximum 72 bytes)."
    if password.isalpha() or password.isdigit():
        return "Password must contain both letters and numbers or symbols."
    return None


def _login_key(email):
    client_ip = request.access_route[0] if request.access_route else request.remote_addr
    return f"{client_ip}|{email}"


def _seconds_locked(key):
    record = _failed_logins.get(key)
    if not record:
        return 0
    attempts, first_failure = record
    elapsed = time.time() - first_failure
    if elapsed > LOGIN_LOCKOUT_SECONDS:
        _failed_logins.pop(key, None)
        return 0
    if attempts >= MAX_FAILED_LOGINS:
        return int(LOGIN_LOCKOUT_SECONDS - elapsed)
    return 0


def _record_failed_login(key):
    attempts, first_failure = _failed_logins.get(key, (0, time.time()))
    _failed_logins[key] = (attempts + 1, first_failure)


def _check_password(user, password):
    global _DUMMY_PASSWORD_HASH
    if user and user.password_hash:
        return bcrypt.check_password_hash(user.password_hash, password)
    if _DUMMY_PASSWORD_HASH is None:
        _DUMMY_PASSWORD_HASH = _hash_password("rabbit-hole-dummy-password")
    bcrypt.check_password_hash(_DUMMY_PASSWORD_HASH, password)
    return False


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

    if os.getenv("BREVO_API_KEY", "").strip():
        # With Brevo only the sender address is required.
        mail_server, mail_username, mail_password = "brevo", sender, "brevo"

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

    return _deliver_message(message)


def _mail_settings():
    mail_server = os.getenv("MAIL_SERVER", "smtp.gmail.com")
    mail_port = int(os.getenv("MAIL_PORT", "587"))
    mail_username = os.getenv("MAIL_USERNAME")
    mail_password = os.getenv("MAIL_PASSWORD", "").replace(" ", "").strip()
    sender = os.getenv("MAIL_DEFAULT_SENDER") or mail_username
    if os.getenv("BREVO_API_KEY", "").strip():
        # With Brevo only the sender address is required.
        mail_server, mail_username, mail_password = "brevo", sender, "brevo"
    return mail_server, mail_port, mail_username, mail_password, sender


def _public_link(url):
    """Rewrite a link to APP_BASE_URL so it opens the public site from e-mail."""
    public_base_url = os.getenv("APP_BASE_URL", "").strip().rstrip("/")
    if not public_base_url:
        return url
    parsed_link = urlparse(url)
    link = public_base_url + parsed_link.path
    if parsed_link.query:
        link += "?" + parsed_link.query
    return link


def _deliver_message(message):
    """Send a built EmailMessage with Brevo (Render) or Gmail SMTP (local)."""
    mail_server, mail_port, mail_username, mail_password, sender = _mail_settings()

    # Render's free plan blocks outgoing SMTP ports (25, 465, 587), so on the
    # live site the e-mail is sent through Brevo's HTTPS API (port 443) instead.
    # Locally, without BREVO_API_KEY, the original Gmail SMTP code is used.
    brevo_api_key = os.getenv("BREVO_API_KEY", "").strip()
    if brevo_api_key:
        return _send_with_brevo(brevo_api_key, sender, message)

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
        current_app.logger.exception("Could not send Rabbit Hole email")
        return False


def _send_with_brevo(api_key, sender, message):
    """Send an already-built EmailMessage through the Brevo HTTP API."""
    text_part = message.get_body(preferencelist=("plain",))
    html_part = message.get_body(preferencelist=("html",))
    try:
        response = requests.post(
            "https://api.brevo.com/v3/smtp/email",
            headers={
                "api-key": api_key,
                "accept": "application/json",
                "content-type": "application/json",
            },
            json={
                "sender": {"name": "Rabbit Hole", "email": sender},
                "to": [{"email": message["To"]}],
                "subject": message["Subject"],
                "textContent": text_part.get_content() if text_part else "",
                "htmlContent": html_part.get_content() if html_part else "",
            },
            timeout=15,
        )
        if response.status_code >= 400:
            current_app.logger.error(
                "Brevo rejected the verification email (%s): %s",
                response.status_code, response.text[:300]
            )
            return False
        return True
    except requests.RequestException:
        current_app.logger.exception("Could not reach Brevo to send the verification email")
        return False


def _register_form_again(username, email):
    """Show the sign-up form again with the username and e-mail still filled
    in, so only the password has to be re-entered. The flashed error message
    is shown on the same page."""
    return render_template(
        "register.html",
        form_username=username,
        form_email=email
    )


def _login_form_again(email):
    """Show the login form again with the e-mail still filled in."""
    return render_template("login.html", form_email=email)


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
            return _register_form_again(username, email)

        if password != confirm_password:
            flash("Passwords do not match.", "error")
            return _register_form_again(username, email)

        if len(username) > 80:
            flash("Username must be 80 characters or fewer.", "error")
            return _register_form_again(username, email)

        password_error = _password_problem(password)
        if password_error:
            flash(password_error, "error")
            return _register_form_again(username, email)

        if User.query.filter_by(username=username).first():
            flash("This username is already taken.", "error")
            return _register_form_again(username, email)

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

        password_hash = _hash_password(password)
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
            flash("Account created. You can log in now. We also sent a verification link to your inbox (it expires in 60 minutes).", "success")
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

        attempt_key = _login_key(email)
        locked_for = _seconds_locked(attempt_key)
        if locked_for:
            minutes = max(1, (locked_for + 59) // 60)
            flash(
                f"Too many failed attempts. Please wait {minutes} minute"
                f"{'s' if minutes != 1 else ''} and try again.",
                "error"
            )
            return _login_form_again(email)

        user = User.query.filter_by(email=email).first()

        if not user:
            _record_failed_login(attempt_key)
            flash("No account found with this email address. Check the spelling or sign up.", "error")
            return _login_form_again(email)

        if not user.password_hash:
            flash("This account uses Google sign-in. Use 'Continue with Google' below.", "error")
            return _login_form_again(email)

        if _check_password(user, password):
            _failed_logins.pop(attempt_key, None)

            destination = get_safe_next_url()
            # Clearing the session before signing in prevents session fixation.
            session.clear()
            session.permanent = True
            session["user"] = {"id": user.id, "username": user.username, "role": user.role}
            session["user_id"] = user.id
            if user.is_verified:
                flash("Welcome back!", "success")
            else:
                # Unverified users may still log in, so nobody is locked out if
                # the e-mail is delayed or lands in spam. They are reminded instead.
                flash(
                    "Welcome! Your email is not verified yet. Please click the link "
                    "we sent you (check your spam folder too).",
                    "warning"
                )
            return redirect(destination or url_for("home"))

        _record_failed_login(attempt_key)
        flash("Incorrect password. Please try again.", "error")
        return _login_form_again(email)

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
    try:
        token = oauth.google.authorize_access_token()
        user_info = token.get("userinfo")
        if not user_info:
            user_info = oauth.google.userinfo()
    except Exception:
        # Happens when the user cancels on Google's screen or the
        # OAuth state no longer matches (e.g. an old browser tab).
        current_app.logger.exception("Google sign-in failed")
        flash("Google sign-in was cancelled or could not be completed. Please try again.", "error")
        return redirect(url_for("auth.login"))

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
    session.permanent = True
    session["user"] = {
        "id": user.id, "username": user.username,
        "email": user.email, "role": user.role
    }
    session["user_id"] = user.id
    flash("Welcome to Rabbit Hole!", "success")
    return redirect(destination or url_for("home"))


@auth.route("/change-password", methods=["POST"])
def change_password():
    """Let an e-mail/password user change their password from the profile page."""
    user_id = session.get("user_id")
    if not user_id:
        flash("Please sign in first.", "info")
        return redirect(url_for("auth.login"))

    user = db.session.get(User, user_id)
    if user is None:
        session.clear()
        return redirect(url_for("auth.login"))

    current_password = request.form.get("current_password", "")
    new_password = request.form.get("new_password", "")
    confirm_password = request.form.get("confirm_new_password", "")

    # Google-only accounts have no password yet, so they can set one
    # without entering a current password.
    if user.password_hash and not bcrypt.check_password_hash(user.password_hash, current_password):
        flash("Your current password is incorrect.", "error")
        return redirect(url_for("profile_settings") + "#security")

    if new_password != confirm_password:
        flash("The new passwords do not match.", "error")
        return redirect(url_for("profile_settings") + "#security")

    password_error = _password_problem(new_password)
    if password_error:
        flash(password_error, "error")
        return redirect(url_for("profile_settings") + "#security")

    user.password_hash = _hash_password(new_password)
    db.session.commit()
    flash("Your password has been updated.", "success")
    return redirect(url_for("profile_settings") + "#security")


# --------------------------------------------------
# FORGOT / RESET PASSWORD
# --------------------------------------------------

def _reset_serializer():
    return URLSafeTimedSerializer(
        current_app.config["SECRET_KEY"],
        salt="rabbit-hole-password-reset-v1"
    )


def _make_reset_token(user):
    # Part of the current password hash is included, so the link stops
    # working as soon as the password has been changed (single use).
    return _reset_serializer().dumps({
        "user_id": user.id,
        "ph": (user.password_hash or "")[-12:]
    })


def _send_password_reset_email(user):
    mail_server, mail_port, mail_username, mail_password, sender = _mail_settings()
    if not all((mail_server, mail_username, mail_password, sender)):
        current_app.logger.warning("Password reset email not sent: mail settings missing.")
        return False

    reset_url = _public_link(
        url_for("auth.reset_password", token=_make_reset_token(user), _external=True)
    )
    safe_username = escape(user.username or "there")
    safe_url = escape(reset_url, quote=True)

    message = EmailMessage()
    message["Subject"] = "Reset your Rabbit Hole password"
    message["From"] = sender
    message["To"] = user.email
    message.set_content(
        f"Hello {user.username},\n\n"
        "We received a request to reset your Rabbit Hole password. "
        "Open the link below within 60 minutes to choose a new one:\n\n"
        f"{reset_url}\n\n"
        "If you did not ask for this, you can ignore this email. "
        "Your password will not change.\n\nRabbit Hole"
    )
    message.add_alternative(
        f"""<!doctype html>
<html lang="en"><body style="margin:0;padding:0;background-color:#f7f4ee;">
<table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0" style="background-color:#f7f4ee;">
<tr><td align="center" style="padding:28px 14px;">
<table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0"
       style="max-width:540px;background-color:#fffdfa;border:1px solid #e7dfd3;border-radius:16px;">
<tr><td style="padding:32px 26px;font-family:Arial,Helvetica,sans-serif;color:#282722;">
  <p style="margin:0 0 24px;font-family:Georgia,serif;font-size:21px;font-weight:bold;">Rabbit<span style="color:#c3512e;">Hole</span></p>
  <h1 style="margin:0 0 14px;font-family:Georgia,serif;font-size:27px;font-weight:600;">Reset your password</h1>
  <p style="margin:0 0 22px;font-size:15px;line-height:1.7;color:#625c53;">Hello {safe_username}, click the button below to choose a new password. The link expires in 60 minutes.</p>
  <table role="presentation" cellspacing="0" cellpadding="0" border="0" style="margin:0 0 24px;"><tr>
    <td align="center" bgcolor="#29483e" style="border-radius:9px;">
      <a href="{safe_url}" target="_blank" style="display:inline-block;padding:15px 24px;border-radius:9px;background-color:#29483e;color:#ffffff;font-size:15px;font-weight:bold;text-decoration:none;">Choose a new password</a>
    </td></tr></table>
  <p style="margin:0 0 8px;font-size:13px;line-height:1.6;color:#81796d;">If the button does not work, copy this address into your browser:</p>
  <p style="margin:0 0 22px;font-size:13px;overflow-wrap:anywhere;word-break:break-word;"><a href="{safe_url}" style="color:#29483e;">{safe_url}</a></p>
  <p style="margin:0;font-size:12px;color:#81796d;">If you did not ask for this, you can ignore this email.</p>
</td></tr></table>
</td></tr></table>
</body></html>""",
        subtype="html"
    )
    return _deliver_message(message)


@auth.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    email = ""
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        user = User.query.filter_by(email=email).first() if email else None

        if not email:
            flash("Please enter your email address.", "error")
        elif not user:
            flash("No account found with this email address. Check the spelling or sign up.", "error")
        elif not user.password_hash:
            flash("This account uses Google sign-in, so it has no password to reset. Use 'Continue with Google' on the login page.", "warning")
        elif _send_password_reset_email(user):
            flash("We've sent a password reset link to your email. Check your inbox and spam folder. The link expires in 60 minutes.", "success")
            return redirect(url_for("auth.login"))
        else:
            flash("The reset email could not be sent. Please try again in a moment.", "error")

    return render_template("forgot_password.html", form_email=email)


@auth.route("/reset-password/<token>", methods=["GET", "POST"])
def reset_password(token):
    try:
        payload = _reset_serializer().loads(token, max_age=3600)
    except SignatureExpired:
        flash("That reset link has expired. Please request a new one.", "warning")
        return redirect(url_for("auth.forgot_password"))
    except BadSignature:
        flash("That reset link is invalid. Please request a new one.", "error")
        return redirect(url_for("auth.forgot_password"))

    user = db.session.get(User, payload.get("user_id"))
    if not user or (user.password_hash or "")[-12:] != payload.get("ph"):
        flash("That reset link has already been used. Please request a new one.", "warning")
        return redirect(url_for("auth.forgot_password"))

    if request.method == "POST":
        new_password = request.form.get("new_password", "")
        confirm_password = request.form.get("confirm_new_password", "")

        if new_password != confirm_password:
            flash("Passwords do not match.", "error")
        else:
            password_error = _password_problem(new_password)
            if password_error:
                flash(password_error, "error")
            else:
                user.password_hash = _hash_password(new_password)
                # Opening the link proves the user owns this e-mail address.
                user.is_verified = True
                db.session.commit()
                flash("Your password has been reset. You can now log in with your new password.", "success")
                return redirect(url_for("auth.login"))

    return render_template("reset_password.html", token=token, username=user.username)


# --------------------------------------------------
# DELETE ACCOUNT
# --------------------------------------------------

@auth.route("/account/delete", methods=["POST"])
def delete_account():
    """Permanently delete the signed-in user and everything that belongs to
    them. Topics and generated articles are shared content, so they stay."""
    user_id = session.get("user_id")
    if not user_id:
        flash("Please sign in first.", "info")
        return redirect(url_for("auth.login"))

    user = db.session.get(User, user_id)
    if user is None:
        session.clear()
        return redirect(url_for("home"))

    if request.form.get("confirm_delete") != "yes":
        flash("Account was not deleted.", "info")
        return redirect(url_for("profile_settings"))

    try:
        # db.session.query() is used instead of Model.query because Article
        # and SearchHistory have their own column called "query".
        journey_ids = [
            journey_id for (journey_id,) in
            db.session.query(Journey.id).filter_by(user_id=user.id).all()
        ]
        if journey_ids:
            db.session.query(JourneyStep).filter(
                JourneyStep.journey_id.in_(journey_ids)
            ).delete(synchronize_session=False)

        # Child rows first, then the user, so no foreign key blocks the delete.
        for model in (Journey, Annotation, SavedArticle,
                      TopicVisit, ArticleVisit, SearchHistory):
            db.session.query(model).filter_by(user_id=user.id).delete(
                synchronize_session=False
            )

        db.session.delete(user)
        db.session.commit()
    except Exception:
        db.session.rollback()
        current_app.logger.exception("Could not delete account %s", user_id)
        flash("Your account could not be deleted. Please try again.", "error")
        return redirect(url_for("profile_settings"))

    session.clear()
    flash("Your account and all your saved data have been permanently deleted.", "success")
    return redirect(url_for("home"))