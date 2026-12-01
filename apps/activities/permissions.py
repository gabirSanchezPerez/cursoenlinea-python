from apps.courses.permissions import can_manage_subject


def can_manage_activities(actor, subject):
    return can_manage_subject(actor, subject)
