from django.db import models
from django.contrib.auth.models import User
import uuid


class Election(models.Model):

    name = models.CharField(max_length=100)

    start_time = models.DateTimeField()

    end_time = models.DateTimeField()

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class Candidate(models.Model):

    election = models.ForeignKey(
        Election,
        on_delete=models.CASCADE,
        related_name="candidates"
    )

    name = models.CharField(max_length=100)

    party = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.name} ({self.election.name})"


class EmailVerification(models.Model):

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE
    )

    token = models.UUIDField(
        default=uuid.uuid4,
        unique=True
    )

    is_verified = models.BooleanField(
        default=False
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"{self.user.username} - Verified: {self.is_verified}"

class Vote(models.Model):

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    election = models.ForeignKey(
        Election,
        on_delete=models.CASCADE
    )

    candidate = models.ForeignKey(
        Candidate,
        on_delete=models.CASCADE
    )

    vote_hash = models.CharField(
        max_length=256,
        blank=True,
        null=True
    )

    voted_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"{self.user.username} → {self.candidate.name} ({self.election.name})"