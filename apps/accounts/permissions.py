def is_active_account(actor):
    if actor is None or not actor.is_authenticated:
        return False
    return actor.is_active


def has_role(actor, role):
    return is_active_account(actor) and actor.role == role
