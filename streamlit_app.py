"""RADHA Streamlit Community Cloud entry point.

This UI reuses the existing Flask application factory, SQLAlchemy models,
password hashing, clinic records, appointment rules, Groq assistant and WHO RAG.
It does not create a second database schema or duplicate the knowledge base.
"""
from __future__ import annotations

import os
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import streamlit as st
from werkzeug.security import check_password_hash, generate_password_hash

# Streamlit secrets are mapped into the environment before importing config.py.
try:
    for key in ("SECRET_KEY", "GROQ_API_KEY", "DATABASE_URL", "RADHA_ENV", "ADMIN_EMAIL", "ADMIN_PASSWORD"):
        value = st.secrets.get(key)
        if value:
            os.environ[key] = str(value)
except Exception:
    pass

os.environ.setdefault("RADHA_ENV", "production")
from app import create_app  # noqa: E402
from database.models import (  # noqa: E402
    APPT_APPROVED, APPT_PENDING, APPT_REJECTED, APPOINTMENT_STATUSES,
    ROLE_ADMIN, ROLE_PATIENT, ROLE_PROVIDER, TIME_SLOTS,
    AIInteraction, Appointment, Clinic, User,
)
from extensions import db  # noqa: E402
from database.db import ensure_admin_from_env  # noqa: E402
from ai.ai_assistant import generate_ai_response  # noqa: E402

st.set_page_config(page_title="RADHA Healthcare", page_icon="🩺", layout="wide")
st.title("RADHA | Healthcare Navigation & AI Assistant")
st.caption("Discover verified clinics, request appointments, and explore evidence-based health information.")

@st.cache_resource
def get_flask_app():
    app = create_app()
    with app.app_context():
        db.create_all()
        ensure_admin_from_env()
    return app

flask_app = get_flask_app()


def current_user():
    user_id = st.session_state.get("user_id")
    if not user_id:
        return None
    with flask_app.app_context():
        user = db.session.get(User, user_id)
        if not user or not user.is_active:
            st.session_state.pop("user_id", None)
            return None
        return {"id": user.id, "name": user.full_name, "email": user.email,
                "role": user.role, "phone": user.phone}


def login_panel():
    st.subheader("Sign in or create an account")
    login_tab, register_tab = st.tabs(["Sign in", "Register"])
    with login_tab:
        with st.form("login_form"):
            email = st.text_input("Email", key="login_email").strip().lower()
            password = st.text_input("Password", type="password", key="login_password")
            submitted = st.form_submit_button("Sign in", use_container_width=True)
        if submitted:
            with flask_app.app_context():
                user = User.query.filter_by(email=email).first()
                if user and user.is_active and check_password_hash(user.password_hash, password):
                    st.session_state.user_id = user.id
                    st.rerun()
                st.error("Incorrect email or password.")
    with register_tab:
        with st.form("register_form"):
            name = st.text_input("Full name")
            reg_email = st.text_input("Email address").strip().lower()
            phone = st.text_input("Phone (optional)")
            reg_password = st.text_input("Password", type="password")
            confirm = st.text_input("Confirm password", type="password")
            submitted = st.form_submit_button("Create patient account", use_container_width=True)
        if submitted:
            if len(name.strip()) < 2 or "@" not in reg_email:
                st.error("Enter a valid name and email address.")
            elif len(reg_password) < 8 or not any(c.isalpha() for c in reg_password) or not any(c.isdigit() for c in reg_password):
                st.error("Password must be at least 8 characters and contain a letter and a number.")
            elif reg_password != confirm:
                st.error("Passwords do not match.")
            else:
                with flask_app.app_context():
                    if User.query.filter_by(email=reg_email).first():
                        st.error("An account with this email already exists.")
                    else:
                        user = User(full_name=name.strip(), email=reg_email,
                                    phone=phone.strip() or None, role=ROLE_PATIENT)
                        user.set_password(reg_password)
                        db.session.add(user)
                        db.session.commit()
                        st.session_state.user_id = user.id
                        st.success("Account created.")
                        st.rerun()


def clinic_directory():
    st.subheader("Verified clinic directory")
    search = st.text_input("Search by clinic, district, address or service")
    with flask_app.app_context():
        clinics = Clinic.query.filter_by(is_verified=True).order_by(Clinic.name).all()
        rows = [{"ID": c.id, "Clinic": c.name, "District": c.district,
                 "Address": c.address, "Phone": c.phone,
                 "Services": c.services} for c in clinics]
    if search:
        q = search.casefold()
        rows = [r for r in rows if q in " ".join(str(v) for v in r.values()).casefold()]
    if rows:
        st.dataframe(rows, use_container_width=True, hide_index=True)
    else:
        st.info("No verified clinics match your search.")


def appointment_panel(user):
    st.subheader("Request an appointment")
    with flask_app.app_context():
        clinics = Clinic.query.filter_by(is_verified=True).order_by(Clinic.name).all()
        choices = {f"{c.name} — {c.district}": c.id for c in clinics}
    if not choices:
        st.info("There are currently no verified clinics available for booking.")
        return
    with st.form("appointment_request"):
        selected = st.selectbox("Clinic", list(choices))
        preferred_date = st.date_input("Preferred date", min_value=date.today(), max_value=date.today() + timedelta(days=180))
        slot_label = st.selectbox("Preferred time", [label for _, label in TIME_SLOTS])
        reason = st.text_area("Reason for visit (do not include identifying or extensive medical details)", max_chars=300)
        submit = st.form_submit_button("Send appointment request")
    if submit:
        if len(reason.strip()) < 5:
            st.error("Please provide a brief reason (at least 5 characters).")
            return
        slot = next(value for value, label in TIME_SLOTS if label == slot_label)
        with flask_app.app_context():
            clinic_id = choices[selected]
            duplicate = Appointment.query.filter_by(patient_id=user["id"], clinic_id=clinic_id,
                preferred_date=preferred_date, status=APPT_PENDING).first()
            if duplicate:
                st.warning("You already have a pending request for this clinic on that date.")
            else:
                db.session.add(Appointment(patient_id=user["id"], clinic_id=clinic_id,
                    preferred_date=preferred_date, preferred_slot=slot,
                    reason=reason.strip(), status=APPT_PENDING))
                db.session.commit()
                st.success("Request submitted. It remains pending until the clinic confirms it.")
    with flask_app.app_context():
        appointments = Appointment.query.filter_by(patient_id=user["id"]).order_by(Appointment.created_at.desc()).all()
        appointment_rows = [{"Clinic": a.clinic.name, "Date": a.preferred_date.isoformat(),
            "Time": a.slot_label, "Status": a.status, "Reason": a.reason} for a in appointments]
    if appointment_rows:
        st.markdown("**Your appointment requests**")
        st.dataframe(appointment_rows, use_container_width=True, hide_index=True)


def assistant_panel(user):
    st.subheader("RADHA AI — evidence-based health information")
    st.warning("RADHA provides general information, not diagnosis or treatment. Do not enter names, addresses, contact details, or other identifying health information. For emergencies, contact local emergency services immediately.")
    with st.form("ask_radha"):
        question = st.text_area("Your general health question", max_chars=1000, height=110)
        language = st.selectbox("Response language", ["en", "ur"], format_func=lambda x: "English" if x == "en" else "Urdu")
        ask = st.form_submit_button("Ask RADHA", use_container_width=True)
    if ask:
        if len(question.strip()) < 5:
            st.error("Please enter a longer question.")
        else:
            with st.spinner("Checking verified healthcare sources and preparing a response..."):
                result = generate_ai_response(query=question.strip(), workflow="health_education", language=language)
            if result.get("emergency"):
                st.error(result.get("answer", "Seek urgent medical help."))
            elif result.get("ok"):
                st.markdown(result.get("answer", "No response was returned."))
            else:
                st.error("The assistant is temporarily unavailable. Please try again later.")
            with flask_app.app_context():
                db.session.add(AIInteraction(user_id=user["id"], question=question.strip(),
                    response=result.get("answer", "")[:12000],
                    status="answered" if result.get("ok") else "error"))
                db.session.commit()


def admin_panel():
    st.subheader("Administrator overview")
    with flask_app.app_context():
        stats = {"Users": User.query.count(), "Clinics": Clinic.query.count(),
                 "Verified clinics": Clinic.query.filter_by(is_verified=True).count(),
                 "Appointments": Appointment.query.count(),
                 "Pending appointments": Appointment.query.filter_by(status=APPT_PENDING).count()}
        cols = st.columns(len(stats))
        for col, (label, value) in zip(cols, stats.items()):
            col.metric(label, value)
        st.markdown("**Appointment management**")
        appointments = Appointment.query.order_by(Appointment.created_at.desc()).all()
        for appt in appointments:
            with st.expander(f"#{appt.id} · {appt.clinic.name} · {appt.status}"):
                st.write(f"Patient: {appt.patient.full_name} | Date: {appt.preferred_date} | Slot: {appt.slot_label}")
                st.write(f"Reason: {appt.reason}")
                if appt.status == APPT_PENDING:
                    left, right = st.columns(2)
                    if left.button("Approve", key=f"approve_{appt.id}"):
                        appt.status = APPT_APPROVED
                        appt.decided_by_id = st.session_state.user_id
                        appt.decided_at = datetime.now(timezone.utc).replace(tzinfo=None)
                        db.session.commit()
                        st.rerun()
                    if right.button("Reject", key=f"reject_{appt.id}"):
                        appt.status = APPT_REJECTED
                        appt.decided_by_id = st.session_state.user_id
                        appt.decided_at = datetime.now(timezone.utc).replace(tzinfo=None)
                        db.session.commit()
                        st.rerun()

user = current_user()
with st.sidebar:
    st.markdown("### RADHA")
    if user:
        st.write(f"Signed in as **{user['name']}**")
        st.caption(user["role"].title())
        if st.button("Sign out", use_container_width=True):
            st.session_state.pop("user_id", None)
            st.rerun()
    else:
        st.info("Sign in to request appointments and use the AI assistant.")

if not user:
    clinic_directory()
    login_panel()
else:
    tabs = ["Clinics", "Appointments", "RADHA AI"]
    if user["role"] == ROLE_ADMIN:
        tabs.append("Admin")
    selected_tabs = st.tabs(tabs)
    with selected_tabs[0]: clinic_directory()
    with selected_tabs[1]:
        if user["role"] == ROLE_PATIENT:
            appointment_panel(user)
        else:
            st.info("Appointment requests are available to patient accounts. Providers can manage bookings in the Flask portal.")
    with selected_tabs[2]: assistant_panel(user)
    if user["role"] == ROLE_ADMIN:
        with selected_tabs[3]: admin_panel()

# Avoid keeping ORM sessions attached across Streamlit reruns.
with flask_app.app_context():
    db.session.remove()
