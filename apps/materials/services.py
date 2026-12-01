from django.core.exceptions import PermissionDenied
from django.db import transaction

from apps.courses.models import Subject
from apps.courses.services import publish_draft

from .models import Material
from .permissions import can_manage_materials


@transaction.atomic
def publish_material(actor, *, material_id):
    subject_id = Material.objects.values_list("subject_id", flat=True).get(
        pk=material_id
    )
    subject = Subject.objects.select_for_update().get(pk=subject_id)
    if not can_manage_materials(actor, subject):
        raise PermissionDenied
    material = Material.objects.select_for_update().get(pk=material_id, subject=subject)
    return publish_draft(material)
