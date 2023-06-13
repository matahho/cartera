from django.contrib.auth.models import AbstractUser
from django.db import models
from model_utils.models import TimeStampedModel
from rest_framework_simplejwt.tokens import RefreshToken


class User(AbstractUser, TimeStampedModel):
    """
    This model is a wrapper for the User model on the core's database, so it will not be either stored
    or migrated on the local database.

    Only the definition of the required fields is needed. Addition, deletion, and change of the fields
    is simple because there is no need to worry about migration issues. But in any case, the defined
    fields should comply with the original User model's signature.
    """

    phone_number = models.CharField(blank=True, null=True, default=None, max_length=256)
    is_verified = models.BooleanField(default=False)
    is_broker = models.BooleanField(default=False)

    def get_jwt_token(self):
        refresh = RefreshToken.for_user(self)
        return {
            'refresh': str(refresh),
            'access': str(refresh.access_token),
        }
