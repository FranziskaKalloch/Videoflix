'''Build and send account activation and password reset emails.'''

from pathlib import Path
from email.mime.image import MIMEImage

from django.core.mail import EmailMessage
from django.template.loader import render_to_string
from django.conf import settings
from django.urls import reverse
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode


def send_activation_mail(request, user, activation_token):
    ''' Send an account activation email with an HTML template and an embedded logo. '''
    uidb64 = urlsafe_base64_encode(force_bytes(user.pk))

    activation_path = reverse(
        "activation-mail",
        kwargs={
            "uidb64": uidb64,
            "token": activation_token,
        },
    )
    
    activation_url = (
        "http://127.0.0.1:5500/pages/auth/activate.html"
        f"?uid={uidb64}&token={activation_token}"
    )

    html_content = render_to_string(
        "activation.html",
        {
            "user": user,
            "activation_url": activation_url,
        },
    )

    email = EmailMessage(
        subject="Bitte aktiviere deinen Account",
        body=html_content,
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=[user.email],
    )
    email.content_subtype = "html"
    email.mixed_subtype = "related"

    logo_path = (
        Path(settings.BASE_DIR)
        / "accounts"
        / "templates"
        / "logo.png"
    )

    with logo_path.open("rb") as logo_file:
        logo = MIMEImage(logo_file.read(), _subtype="png")

    logo.add_header("Content-ID", "<logo>")
    logo.add_header(
        "Content-Disposition",
        "inline",
        filename="logo.png",
    )
    email.attach(logo)

    email.send(fail_silently=False)
    
def send_password_reset_mail(request, user, reset_token):
    ''' Build a password reset link and send it to the user's email address. '''
    uidb64 = urlsafe_base64_encode(force_bytes(user.pk))
    
    reset_path = reverse("confirm-password", kwargs={'uidb64': uidb64, 'token': reset_token}) # reverse() baut den Pfad mit Benutzer-ID und Token.
    reset_url = (
        "http://127.0.0.1:5500/pages/auth/confirm_password.html"
        f"?uid={uidb64}&token={reset_token}") 
    
    from_email = settings.DEFAULT_FROM_EMAIL
    recipient_list = [user.email]
    
    subject = 'Bitte ändere dein Passwort'
    
    html_content = render_to_string(
        "reset_password.html",
        {
            "user": user,
            "reset_url": reset_url,
        },
    )

    email = EmailMessage(
        subject=subject,
        body=html_content,
        from_email=from_email,
        to=recipient_list,
    )
    email.content_subtype = "html"
    email.mixed_subtype = "related"

    logo_path = Path(settings.BASE_DIR) / "accounts/templates/logo.png"

    with logo_path.open("rb") as logo_file:
        logo = MIMEImage(logo_file.read(), _subtype="png")

    logo.add_header("Content-ID", "<logo>")
    logo.add_header(
        "Content-Disposition",
        "inline",
        filename="logo.png",
    )
    email.attach(logo)
    email.send(fail_silently=False)