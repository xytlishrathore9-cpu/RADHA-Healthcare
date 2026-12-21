"""Business rules shared by several blueprints (permissions and status changes)."""
from database.models import (
    APPT_APPROVED, APPT_PENDING, APPT_REJECTED, VERIF_APPROVED, VERIF_PENDING, VERIF_REJECTED,
    HealthArticle, ProviderVerification, utcnow,
)
from extensions import db
from utils import slugify


def can_manage_clinic(user, clinic) -> bool:
    return bool(user.is_authenticated and (user.is_admin or (user.is_provider and clinic.owner_id == user.id)))


def can_decide_appointment(user, appointment) -> bool:
    return can_manage_clinic(user, appointment.clinic)


def decide_appointment(appointment, user, action: str, note: str = ""):
    """Approve or reject a Pending appointment. Only the clinic's provider or an admin may do this."""
    if not can_decide_appointment(user, appointment):
        raise PermissionError("You cannot manage this appointment.")
    if appointment.status != APPT_PENDING:
        raise ValueError("Only pending requests can be decided.")
    if action not in {"approve", "reject"}:
        raise ValueError("Unknown action.")
    if action == "approve" and not appointment.clinic.is_verified:
        raise ValueError("This clinic is not verified, so requests cannot be approved.")
    appointment.status = APPT_APPROVED if action == "approve" else APPT_REJECTED
    appointment.response_note = (note or "").strip()[:300] or None
    appointment.decided_by_id = user.id
    appointment.decided_at = utcnow()
    db.session.commit()
    return appointment


def set_clinic_verification(clinic, admin, approve: bool, notes: str = ""):
    """Verify or un-verify a clinic. Administrators only."""
    if not (admin.is_authenticated and admin.is_admin):
        raise PermissionError("Only administrators can verify clinics.")
    record = next((v for v in clinic.verifications if v.status == VERIF_PENDING), None)
    if record is None:
        last = clinic.verifications[0] if clinic.verifications else None
        record = ProviderVerification(
            clinic=clinic, provider_id=clinic.owner_id,
            license_number=last.license_number if last else None,
        )
        db.session.add(record)
    record.status = VERIF_APPROVED if approve else VERIF_REJECTED
    record.notes = (notes or "").strip()[:300] or None
    record.reviewed_by_id = admin.id
    record.reviewed_at = utcnow()
    clinic.is_verified = approve
    clinic.verified_at = utcnow() if approve else None
    clinic.verified_by_id = admin.id if approve else None
    db.session.commit()
    return record


def unique_slug(title: str, exclude_id=None) -> str:
    base = slugify(title)
    slug, n = base, 2
    while True:
        existing = HealthArticle.query.filter_by(slug=slug).first()
        if existing is None or existing.id == exclude_id:
            return slug
        slug = f"{base}-{n}"
        n += 1
