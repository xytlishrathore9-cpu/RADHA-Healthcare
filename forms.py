"""Flask-WTF forms (all input validation lives here)."""
from datetime import date, timedelta

from flask_wtf import FlaskForm
from wtforms import (
    DateField, PasswordField, SelectField, StringField, SubmitField, TextAreaField,
)
from wtforms.validators import (
    DataRequired, Email, EqualTo, Length, Optional, Regexp, ValidationError,
)

from database.models import ARTICLE_CATEGORIES, TIME_SLOTS, User

PHONE_RE = r"^[0-9+\-\s()]{7,20}$"
PHONE_MSG = "Use digits, spaces, + or - only (7 to 20 characters)."


def _strong_password(_form, field):
    value = field.data or ""
    if not (any(c.isalpha() for c in value) and any(c.isdigit() for c in value)):
        raise ValidationError("Password must contain at least one letter and one number.")


class RegisterForm(FlaskForm):
    full_name = StringField("Full name", validators=[DataRequired(), Length(2, 120)])
    email = StringField("Email", validators=[DataRequired(), Email(), Length(max=254)])
    phone = StringField("Phone (optional)", validators=[Optional(), Regexp(PHONE_RE, message=PHONE_MSG)])
    role = SelectField(
        "Register as",
        choices=[("patient", "Patient"), ("provider", "Healthcare provider")],
        validators=[DataRequired()],
    )
    password = PasswordField("Password", validators=[DataRequired(), Length(8, 128), _strong_password])
    confirm = PasswordField(
        "Confirm password", validators=[DataRequired(), EqualTo("password", message="Passwords do not match.")]
    )
    submit = SubmitField("Create account")

    def validate_email(self, field):
        if User.query.filter_by(email=field.data.strip().lower()).first():
            raise ValidationError("An account with this email already exists.")


class LoginForm(FlaskForm):
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField("Password", validators=[DataRequired()])
    submit = SubmitField("Log in")


class ClinicForm(FlaskForm):
    name = StringField("Clinic name", validators=[DataRequired(), Length(3, 150)])
    district = StringField("City or district", validators=[DataRequired(), Length(2, 80)])
    address = StringField("Address", validators=[DataRequired(), Length(5, 255)])
    phone = StringField("Contact phone", validators=[DataRequired(), Regexp(PHONE_RE, message=PHONE_MSG)])
    email = StringField("Contact email (optional)", validators=[Optional(), Email(), Length(max=254)])
    services = StringField(
        "Services", validators=[DataRequired(), Length(3, 500)],
        description="Separate services with commas, e.g. General medicine, Vaccination, Antenatal care.",
    )
    description = TextAreaField("About the clinic", validators=[Optional(), Length(max=1000)])
    license_number = StringField(
        "Medical registration / licence number", validators=[Optional(), Length(max=60)],
        description="Used only by administrators to verify your clinic. It is never shown publicly.",
    )
    submit = SubmitField("Save clinic")


class AppointmentForm(FlaskForm):
    clinic_id = SelectField("Clinic", coerce=int, validators=[DataRequired()])
    preferred_date = DateField("Preferred date", validators=[DataRequired()])
    preferred_slot = SelectField("Preferred time", choices=list(TIME_SLOTS), validators=[DataRequired()])
    reason = TextAreaField(
        "Reason for visit", validators=[DataRequired(), Length(5, 300)],
        description="Keep it brief (for example: fever for three days, or routine check-up). Do not include your full medical history.",
    )
    submit = SubmitField("Send request")

    def validate_preferred_date(self, field):
        today = date.today()
        if field.data < today:
            raise ValidationError("Choose today or a future date.")
        if field.data > today + timedelta(days=180):
            raise ValidationError("Choose a date within the next 6 months.")


class ArticleForm(FlaskForm):
    title = StringField("Title", validators=[DataRequired(), Length(5, 200)])
    category = SelectField("Category", choices=[(c, c) for c in ARTICLE_CATEGORIES], validators=[DataRequired()])
    summary = TextAreaField("Short summary", validators=[DataRequired(), Length(10, 300)])
    body = TextAreaField(
        "Article text", validators=[DataRequired(), Length(50, 20000)],
        description="Separate paragraphs with a blank line.",
    )
    submit = SubmitField("Save article")


class AssistantForm(FlaskForm):
    question = TextAreaField(
        "Your question", validators=[DataRequired(), Length(5, 1000)],
        description="Ask a general health question. Do not share your name, address or other identifying details.",
    )
    submit = SubmitField("Ask RADHA")
