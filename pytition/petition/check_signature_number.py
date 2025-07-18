from .models import Petition, Moderation, ModerationReason
from .helpers import send_mail_to_moderation
from django.conf import settings
from django.shortcuts import render, redirect
from django.contrib import messages

# for now, if there are too many signatures, we moderate the petition
# it might be better to have another category: "in need of attention"
def check_signature_number(petition):
    if petition.get_signature_number() > settings.MAX_SIGNATURE_NUMBER:
        petition.moderate()
        print(petition.moderate())
        moderation_reason = ModerationReason.objects.create(msg="This petition has more than x signatures.", visible=True)
        moderation = Moderation.objects.create(petition=petition, reason=moderation_reason)
        send_mail_to_moderation(settings.MODERATION_EMAIL, petition, moderation.reason.msg, "petition")
        return True
    else:
        return False