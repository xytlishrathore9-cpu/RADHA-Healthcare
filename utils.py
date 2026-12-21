"""Small helpers: access-control decorators, safe redirects, slugs."""
import re
from functools import wraps
from urllib.parse import urlparse

from flask import abort
from flask_login import current_user, login_required


def roles_required(*roles):
    """Require a logged-in user whose role is in `roles`; otherwise 401 redirect / 403."""
    def decorator(view):
        @wraps(view)
        @login_required
        def wrapped(*args, **kwargs):
            if current_user.role not in roles:
                abort(403)
            return view(*args, **kwargs)
        return wrapped
    return decorator


def safe_next(target):
    """Return `target` only if it is a local path (prevents open redirects)."""
    if not target or not target.startswith("/") or target.startswith("//") or "\\" in target:
        return None
    parts = urlparse(target)
    return None if parts.scheme or parts.netloc else target


def like_pattern(text: str) -> str:
    """Escape LIKE wildcards in user input."""
    escaped = text.replace("\\", "\\\\").replace("%", r"\%").replace("_", r"\_")
    return f"%{escaped}%"


def slugify(text: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug[:200] or "article"
