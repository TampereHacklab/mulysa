from django.conf import settings
from django.db import models
from mailer.models import PRIORITY_DEFERRED


class MembershipEmail(models.Model):
    """
    Links a queued django-mailer message to the application or member it was sent for.

    django-mailer deletes a message once it has been sent, and the delete cascades to this
    row, so a remaining row means the email is still queued or delivery failed.
    """

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        null=True,
        on_delete=models.CASCADE,
        related_name="approval_email",
    )
    application = models.OneToOneField(
        "users.MembershipApplication",
        null=True,
        on_delete=models.CASCADE,
        related_name="confirmation_email",
    )
    message = models.OneToOneField("mailer.Message", on_delete=models.CASCADE)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=(
                    models.Q(user__isnull=True, application__isnull=False)
                    | models.Q(user__isnull=False, application__isnull=True)
                ),
                name="membership_email_has_one_owner",
            )
        ]

    @property
    def failed(self):
        return (
            self.message.priority == PRIORITY_DEFERRED or self.message.retry_count > 0
        )
