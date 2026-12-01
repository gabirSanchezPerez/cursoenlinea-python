from apps.accounts.models import User
from apps.accounts.permissions import has_role


def can_create_subject(actor):
    return has_role(actor, User.Role.ADMIN)


def can_assign_teacher(actor, subject, teacher):
    return (
        can_create_subject(actor)
        and subject.deleted_at is None
        and has_role(teacher, User.Role.TEACHER)
    )


def can_manage_subject(actor, subject):
    if subject.deleted_at is not None or not has_role(actor, User.Role.TEACHER):
        return False
    return subject.teaching_assignments.filter(
        teacher_id=actor.pk, revoked_at__isnull=True
    ).exists()
