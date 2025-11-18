from django.contrib.auth.models import AbstractUser, AnonymousUser
from django.db import models
from model_utils.models import TimeStampedModel


class User(AbstractUser, TimeStampedModel):
    enigma_id = models.BigIntegerField(primary_key=True, editable=False)


class EnigmaUser(AnonymousUser):
    pass
