from django.contrib.auth.models import AbstractUser
from django.db import models
from model_utils.models import TimeStampedModel


class User(AbstractUser, TimeStampedModel):
    enigma_id = models.BigIntegerField(primary_key=True, editable=False)
