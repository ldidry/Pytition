from petition.models import PytitionUser, Organization, Petition, Moderation, ModerationReason, Monitoring, MonitoringReason, Signature
from petition.helpers import send_mail_to_moderation, send_mail_to_moderation_monitor, send_monitoring_mail, send_moderation_mail
from django.conf import settings
from django.db.models import Q
from django.contrib import messages

"""
Anti bot tests for users and organizations: check the number of petitions in a day, the number of monitored or moderated petitions and the total niuùber of signatures.
Four types of monitoring are defined:
    - critical: the user or orga is moderated, emails are sent to admin and user
    - strong: the user or orga is monitored with a strong priority, emails are sent to admin and user, display in admin and dashboard
    - average: the user or orga is monitored with an average priority, display in admin and dashboard
    - low: the user or orga is monitored with a low priority, display in admin
"""


# Check number of petitions in 24h
def check_petition_number_day(user, orga, request):
    # if tests are done on a user
    if orga == None:
        day_petition_number = user.get_day_petition_number()
        
        # Automatic moderation
        if day_petition_number >= settings.DAY_PETITION_CRITICAL:
            if settings.DAY_PETITION_CRITICAL > 0 and not(user.moderated):
                user.moderate()
                user.monitor(False)
                    
                mod_petitions = Petition.objects.filter(user = user)
                for petition in mod_petitions:
                    petition.moderate()
                    petition.monitor(False)
                    # We create a Moderation object associated to each petition of the user
                    moderation_reason= ModerationReason.objects.create(msg=f"More than {settings.DAY_PETITION_CRITICAL} petitions were created in one day by the owner.", visible=True)
                    moderation = Moderation.objects.create(petition=petition, reason=moderation_reason)
                
                # We create a Moderation object associated to the user
                moderation_reason= ModerationReason.objects.create(msg=f"This user has created more than {settings.DAY_PETITION_CRITICAL} petitions in one day.", visible=True)
                moderation = Moderation.objects.create(user=user, reason=moderation_reason)
                
                # We send moderation emails and an error message
                owner_type = "user"
                User = user.user
                send_moderation_mail(User.email, User.username, moderation.reason.msg)
                send_mail_to_moderation(settings.MODERATION_EMAIL, User.username, moderation.reason.msg, owner_type)
                messages.error(request, "Too many petitions were created in one day")

        # strong monitoring
        elif day_petition_number >= settings.DAY_PETITION_STRONG:
            if settings.DAY_PETITION_STRONG > 0:
                if user.moderated or (user.monitored and user.monitoring.last().reason.priority == "strong"):
                    pass
                else:
                    user.monitor()
                    monitoring_reason = MonitoringReason.objects.create(msg=f"This user has created more than {settings.DAY_PETITION_STRONG} petitions in one day.", priority="strong", visible=True)
                    monitoring = Monitoring.objects.create(user=user, reason=monitoring_reason)
                    send_mail_to_moderation_monitor(settings.MODERATION_EMAIL, user.username, monitoring.reason.msg, "user", "strong") 
                    send_monitoring_mail(user.user.email, user.username, "user", user, monitoring.reason.msg)

        # average monitoring
        elif day_petition_number >= settings.DAY_PETITION_AVERAGE:
            if settings.DAY_PETITION_AVERAGE > 0:
                if (user.monitored and (user.monitoring.last().reason.priority == "strong" or user.monitoring.last().reason.priority == "average")) or user.moderated:
                    pass
                else:
                    user.monitor()
                    monitoring_reason = MonitoringReason.objects.create(msg=f"This user has created more than {settings.DAY_PETITION_AVERAGE} petitions in one day.", priority="average", visible=True)
                    monitoring = Monitoring.objects.create(user=user, reason=monitoring_reason)

        # low monitoring
        elif day_petition_number >= settings.DAY_PETITION_LOW:
            if settings.DAY_PETITION_LOW > 0:
                if (user.monitored and (user.monitoring.last().reason.priority == "strong" or user.monitoring.last().reason.priority == "average" or user.monitoring.last().reason.priority == "low")) or user.moderated:
                    pass
                else:
                    user.monitor()
                    monitoring_reason = MonitoringReason.objects.create(msg=f"This user has created more than {settings.DAY_PETITION_LOW} petitions in one day.", priority="low", visible=True)
                    monitoring = Monitoring.objects.create(user=user, reason=monitoring_reason)
    
    # if tests are done on an organization
    else:
        day_petition_number = orga.get_day_petition_number_org()
        # automatic moderation
        if day_petition_number >= settings.DAY_PETITION_CRITICAL:
            if settings.DAY_PETITION_CRITICAL > 0 and not(orga.moderated):
                orga.moderate()
                orga.monitor(False)
                User = user.user
                    
                mod_petitions = Petition.objects.filter(org = orga)
                for petition in mod_petitions:
                    petition.moderate()
                    petition.monitor(False)
                    # We create a Moderation object associated to each petition of the organization
                    moderation_reason= ModerationReason.objects.create(msg=f"More than {settings.DAY_PETITION_CRITICAL} petitions were created in one day by the owner.", visible=True)
                    moderation = Moderation.objects.create(petition=petition, reason=moderation_reason)
                
                # We create a Moderation object associated to the user
                moderation_reason= ModerationReason.objects.create(msg=f"This organization has created more than {settings.DAY_PETITION_CRITICAL} petitions in one day.", visible=True)
                moderation = Moderation.objects.create(org=orga, reason=moderation_reason)
                
                # We send moderation emails and an error message
                owner_type = "organization"
                send_moderation_mail(User.email, User.username, moderation.reason.msg)
                send_mail_to_moderation(settings.MODERATION_EMAIL, User.username, moderation.reason.msg, owner_type)
                messages.error(request, "Too many petitions were created in one day")

        # strong monitoring
        elif day_petition_number >= settings.DAY_PETITION_STRONG:
            if settings.DAY_PETITION_STRONG > 0:
                if orga.moderated or (orga.monitored and orga.monitoring.last().reason.priority == "strong"):
                    pass
                else:
                    orga.monitor()
                    monitoring_reason = MonitoringReason.objects.create(msg=f"This organization has created more than {settings.DAY_PETITION_STRONG} petitions in one day.", priority="strong", visible=True)
                    monitoring = Monitoring.objects.create(org=orga, reason=monitoring_reason)
                    send_mail_to_moderation_monitor(settings.MODERATION_EMAIL, user.username, monitoring.reason.msg, "organization", "strong") 
                    send_monitoring_mail(user.user.email, user.username, "organization", user, monitoring.reason.msg)

        # average monitoring
        elif day_petition_number >= settings.DAY_PETITION_AVERAGE:
            if settings.DAY_PETITION_AVERAGE > 0:
                if (orga.monitored and (orga.monitoring.last().reason.priority == "strong" or orga.monitoring.last().reason.priority == "average")) or orga.moderated:
                    pass
                else:
                    user.monitor()
                    monitoring_reason = MonitoringReason.objects.create(msg=f"This organization has created more than {settings.DAY_PETITION_AVERAGE} petitions in one day.", priority="average", visible=True)
                    monitoring = Monitoring.objects.create(org=orga, reason=monitoring_reason)

        # low monitoring
        elif day_petition_number >= settings.DAY_PETITION_LOW:
            if settings.DAY_PETITION_LOW > 0:
                if (orga.monitored and (orga.monitoring.last().reason.priority == "strong" or orga.monitoring.last().reason.priority == "average" or orga.monitoring.last().reason.priority == "low")) or orga.moderated:
                    pass
                else:
                    orga.monitor()
                    monitoring_reason = MonitoringReason.objects.create(msg=f"This organization has created more than {settings.DAY_PETITION_LOW} petitions in one day.", priority="low", visible=True)
                    monitoring = Monitoring.objects.create(org=orga, reason=monitoring_reason)
            
# check number of monitored or moderated petitions
def check_mon_petition_number(user, orga):
    # if tests are done on a user
    if orga == None:
        petitions = user.petition_set.all()
        petitions = petitions.filter(Q(moderated=True) | Q(monitored=True))
        nb_monitored_petitions = petitions.count()

        # automatic moderation
        if nb_monitored_petitions > settings.MONITORED_PETITIONS_CRITICAL:
            if settings.MONITORED_PETITIONS_CRITICAL > 0 and not(user.moderated):
                user.moderate()
                user.monitor(False)

                mod_petitions = Petition.objects.filter(user = user)
                for petition in mod_petitions:
                    petition.moderate()
                    petition.monitor(False)
                    # We create a Moderation object associated to each petition of the user
                    moderation_reason= ModerationReason.objects.create(msg=f"More than {settings.DAY_PETITION_CRITICAL} petitions were created in one day by the owner.", visible=True)
                    moderation = Moderation.objects.create(petition=petition, reason=moderation_reason)

                moderation_reason = ModerationReason.objects.create(msg=f"This user has more than {settings.MONITORED_PETITIONS_CRITICAL} monitored or moderated petitions.", visible=True)
                moderation = Moderation.objects.create(user=user, reason=moderation_reason)
                send_mail_to_moderation(settings.MODERATION_EMAIL, user, moderation.reason.msg, "user") 
                send_moderation_mail(user.user.email, user.username, moderation.reason.msg)
        
        # strong monitoring
        elif nb_monitored_petitions > settings.MONITORED_PETITIONS_STRONG:
            if settings.MONITORED_PETITIONS_STRONG > 0:
                if user.moderated or (user.monitored and user.monitoring.last().reason.priority == "strong"):
                    pass
                else:
                    user.monitor()
                    monitoring_reason = MonitoringReason.objects.create(msg=f"This user has more than {settings.MONITORED_PETITIONS_STRONG} monitored or moderated petitions.", priority="strong", visible=True)
                    monitoring = Monitoring.objects.create(user=user, reason=monitoring_reason)
                    send_mail_to_moderation_monitor(settings.MODERATION_EMAIL, user.username, monitoring.reason.msg, "user", "strong") 
                    send_monitoring_mail(user.user.email, user.username, "user", user, monitoring.reason.msg)

        # average monitoring
        elif nb_monitored_petitions > settings.MONITORED_PETITIONS_AVERAGE:
            if settings.MONITORED_PETITIONS_AVERAGE > 0:
                if (user.monitored and (user.monitoring.last().reason.priority == "strong" or user.monitoring.last().reason.priority == "average")) or user.moderated:
                    pass
                else:
                    user.monitor()
                    monitoring_reason = MonitoringReason.objects.create(msg=f"This user has more than {settings.MONITORED_PETITIONS_AVERAGE} monitored or moderated petitions.", priority="average", visible=True)
                    monitoring = Monitoring.objects.create(user=user, reason=monitoring_reason)

        # low monitoring
        elif nb_monitored_petitions > settings.MONITORED_PETITIONS_LOW:
            if settings.MONITORED_PETITIONS_LOW > 0:
                if (user.monitored and (user.monitoring.last().reason.priority == "strong" or user.monitoring.last().reason.priority == "average" or user.monitoring.last().reason.priority == "low")) or user.moderated:
                    pass
                else:
                    user.monitor()
                    monitoring_reason = MonitoringReason.objects.create(msg=f"This user has more than {settings.MONITORED_PETITIONS_LOW} monitored or moderated petitions.", priority="low", visible=True)
                    monitoring = Monitoring.objects.create(user=user, reason=monitoring_reason)

    # if tests are done on an orga
    else:
        petitions = orga.petition_set.all()
        petitions = petitions.filter(Q(moderated=True) | Q(monitored=True))
        nb_monitored_petitions = petitions.count()

        # automatic moderation
        if nb_monitored_petitions > settings.MONITORED_PETITIONS_CRITICAL:
            if settings.MONITORED_PETITIONS_CRITICAL > 0 and not(orga.moderated):
                orga.moderate()
                orga.monitor(False)

                mod_petitions = Petition.objects.filter(org = orga)
                for petition in mod_petitions:
                    petition.moderate()
                    petition.monitor(False)
                    # We create a Moderation object associated to each petition of the organization
                    moderation_reason= ModerationReason.objects.create(msg=f"More than {settings.DAY_PETITION_CRITICAL} petitions were created in one day by the owner.", visible=True)
                    moderation = Moderation.objects.create(petition=petition, reason=moderation_reason)
                
                moderation_reason = ModerationReason.objects.create(msg=f"This organization has more than {settings.MONITORED_PETITIONS_CRITICAL} monitored or moderated petitions.", visible=True)
                moderation = Moderation.objects.create(org=orga, reason=moderation_reason)
                send_mail_to_moderation(settings.MODERATION_EMAIL, orga, moderation.reason.msg, "user") 
                send_moderation_mail(user.user.email, orga.name, moderation.reason.msg)
        
        # strong monitoring
        elif nb_monitored_petitions > settings.MONITORED_PETITIONS_STRONG:
            if settings.MONITORED_PETITIONS_STRONG > 0:
                if orga.moderated or (orga.monitored and orga.monitoring.last().reason.priority == "strong"):
                    pass
                else:
                    orga.monitor()
                    monitoring_reason = MonitoringReason.objects.create(msg=f"This user has more than {settings.MONITORED_PETITIONS_STRONG} monitored or moderated petitions.", priority="strong", visible=True)
                    monitoring = Monitoring.objects.create(org=orga, reason=monitoring_reason)
                    send_mail_to_moderation_monitor(settings.MODERATION_EMAIL, orga.name, monitoring.reason.msg, "organization", "strong") 
                    send_monitoring_mail(user.user.email, orga.name, "organization", orga, monitoring.reason.msg)

        # average monitoring
        elif nb_monitored_petitions > settings.MONITORED_PETITIONS_AVERAGE:
            if settings.MONITORED_PETITIONS_AVERAGE > 0:
                if (orga.monitored and (orga.monitoring.last().reason.priority == "strong" or orga.monitoring.last().reason.priority == "average")) or orga.moderated:
                    pass
                else:
                    orga.monitor()
                    monitoring_reason = MonitoringReason.objects.create(msg=f"This organization has more than {settings.MONITORED_PETITIONS_AVERAGE} monitored or moderated petitions.", priority="average", visible=True)
                    monitoring = Monitoring.objects.create(org=orga, reason=monitoring_reason)

        # low monitoring
        elif nb_monitored_petitions > settings.MONITORED_PETITIONS_LOW:
            if settings.MONITORED_PETITIONS_LOW > 0:
                if (orga.monitored and (orga.monitoring.last().reason.priority == "strong" or orga.monitoring.last().reason.priority == "average" or orga.monitoring.last().reason.priority == "low")) or orga.moderated:
                    pass
                else:
                    orga.monitor()
                    monitoring_reason = MonitoringReason.objects.create(msg=f"This organization has more than {settings.MONITORED_PETITIONS_LOW} monitored or moderated petitions.", priority="low", visible=True)
                    monitoring = Monitoring.objects.create(org=orga, reason=monitoring_reason)

# check the total signature number for a user or an organization
def check_user_signature_number(user, orga):
    # if tests are done on a user
    if orga == None:
        nb_signatures = user.get_total_signature_number()

        # automatic moderation
        if nb_signatures > settings.SIGNATURES_TOTAL_CRITICAL:
            if settings.SIGNATURES_TOTAL_CRITICAL > 0 and not(user.moderated):
                user.moderate()
                user.monitor(False)

                mod_petitions = Petition.objects.filter(user = user)
                for petition in mod_petitions:
                    petition.moderate()
                    petition.monitor(False)
                    # We create a Moderation object associated to each petition of the user
                    moderation_reason= ModerationReason.objects.create(msg=f"More than {settings.DAY_PETITION_CRITICAL} petitions were created in one day by the owner.", visible=True)
                    moderation = Moderation.objects.create(petition=petition, reason=moderation_reason)

                moderation_reason = ModerationReason.objects.create(msg=f"This user has more than {settings.SIGNATURES_TOTAL_CRITICAL} signatures in all their petitions.", visible=True)
                moderation = Moderation.objects.create(user=user, reason=moderation_reason)
                send_mail_to_moderation(settings.MODERATION_EMAIL, user, moderation.reason.msg, "user") 
                send_moderation_mail(user.user.email, user.username, moderation.reason.msg)

        # strong monitoring
        elif nb_signatures > settings.SIGNATURES_TOTAL_STRONG:
            if settings.SIGNATURES_TOTAL_STRONG > 0:
                if user.moderated or (user.monitored and user.monitoring.last().reason.priority == "strong"):
                    pass
                else:
                    user.monitor()
                    monitoring_reason = MonitoringReason.objects.create(msg=f"This user has more than {settings.SIGNATURES_TOTAL_STRONG} signatures in all their petitions.", priority="strong", visible=True)
                    monitoring = Monitoring.objects.create(user=user, reason=monitoring_reason)
                    send_mail_to_moderation_monitor(settings.MODERATION_EMAIL, user.username, monitoring.reason.msg, "user", "strong") 
                    send_monitoring_mail(user.user.email, user.username, "user", user, monitoring.reason.msg)

        # average monitoring
        elif nb_signatures > settings.SIGNATURES_TOTAL_AVERAGE:
            if settings.SIGNATURES_TOTAL_AVERAGE > 0:
                if (user.monitored and (user.monitoring.last().reason.priority == "strong" or user.monitoring.last().reason.priority == "average")) or user.moderated:
                    pass
                else:
                    user.monitor()
                    monitoring_reason = MonitoringReason.objects.create(msg=f"This user has more than {settings.SIGNATURES_TOTAL_AVERAGE} signatures in all their petitions.", priority="average", visible=True)
                    monitoring = Monitoring.objects.create(user=user, reason=monitoring_reason)

        # low monitoring
        elif nb_signatures > settings.SIGNATURES_TOTAL_LOW:
            if settings.SIGNATURES_TOTAL_LOW > 0:
                if (user.monitored and (user.monitoring.last().reason.priority == "strong" or user.monitoring.last().reason.priority == "average" or user.monitoring.last().reason.priority == "low")) or user.moderated:
                    pass
                else:
                    user.monitor()
                    monitoring_reason = MonitoringReason.objects.create(msg=f"This user has more than {settings.SIGNATURES_TOTAL_LOW} signatures in all their petitions.", priority="low", visible=True)
                    monitoring = Monitoring.objects.create(user=user, reason=monitoring_reason)

    # if tests are done on an organization
    else:
        nb_signatures = orga.get_total_signature_number()

        # automatic moderation
        if nb_signatures > settings.SIGNATURES_TOTAL_CRITICAL:
            if settings.SIGNATURES_TOTAL_CRITICAL > 0 and not(orga.moderated):
                orga.moderate()
                orga.monitor(False)

                mod_petitions = Petition.objects.filter(org = orga)
                for petition in mod_petitions:
                    petition.moderate()
                    petition.monitor(False)
                    # We create a Moderation object associated each petition of the organization
                    moderation_reason= ModerationReason.objects.create(msg=f"More than {settings.DAY_PETITION_CRITICAL} petitions were created in one day by the owner.", visible=True)
                    moderation = Moderation.objects.create(petition=petition, reason=moderation_reason)

                moderation_reason = ModerationReason.objects.create(msg=f"This organization has more than {settings.SIGNATURES_TOTAL_CRITICAL} signatures in all their petitions.", visible=True)
                moderation = Moderation.objects.create(org=orga, reason=moderation_reason)
                send_mail_to_moderation(settings.MODERATION_EMAIL, orga, moderation.reason.msg, "organization") 
                send_moderation_mail(user.user.email, orga.name, moderation.reason.msg)

        # strong monitoring
        elif nb_signatures > settings.SIGNATURES_TOTAL_STRONG:
            if settings.SIGNATURES_TOTAL_STRONG > 0:
                if orga.moderated or (orga.monitored and orga.monitoring.last().reason.priority == "strong"):
                    pass
                else:
                    orga.monitor()
                    monitoring_reason = MonitoringReason.objects.create(msg=f"This organization has more than {settings.SIGNATURES_TOTAL_STRONG} signatures in all their petitions.", priority="strong", visible=True)
                    monitoring = Monitoring.objects.create(org=orga, reason=monitoring_reason)
                    send_mail_to_moderation_monitor(settings.MODERATION_EMAIL, orga.name, monitoring.reason.msg, "organization", "strong") 
                    send_monitoring_mail(user.user.email, orga.name, "organization", orga, monitoring.reason.msg)

        # average monitoring
        elif nb_signatures > settings.SIGNATURES_TOTAL_AVERAGE:
            if settings.SIGNATURES_TOTAL_AVERAGE > 0:
                if (orga.monitored and (orga.monitoring.last().reason.priority == "strong" or orga.monitoring.last().reason.priority == "average")) or orga.moderated:
                    pass
                else:
                    orga.monitor()
                    monitoring_reason = MonitoringReason.objects.create(msg=f"This organization has more than {settings.SIGNATURES_TOTAL_AVERAGE} signatures in all their petitions.", priority="average", visible=True)
                    monitoring = Monitoring.objects.create(org=orga, reason=monitoring_reason)

        # low monitoring
        elif nb_signatures > settings.SIGNATURES_TOTAL_LOW:
            if settings.SIGNATURES_TOTAL_LOW > 0:
                if (orga.monitored and (orga.monitoring.last().reason.priority == "strong" or orga.monitoring.last().reason.priority == "average" or orga.monitoring.last().reason.priority == "low")) or orga.moderated:
                    pass
                else:
                    orga.monitor()
                    monitoring_reason = MonitoringReason.objects.create(msg=f"This organization has more than {settings.SIGNATURES_TOTAL_LOW} signatures in all their petitions.", priority="low", visible=True)
                    monitoring = Monitoring.objects.create(org=orga, reason=monitoring_reason)

