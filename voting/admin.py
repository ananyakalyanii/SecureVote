from django.contrib import admin
from .models import Election, Candidate, Vote, EmailVerification


class CandidateInline(admin.TabularInline):
    model = Candidate
    extra = 1


@admin.register(Election)
class ElectionAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "start_time",
        "end_time",
        "created_at",
    )
    search_fields = ("name",)
    list_filter = ("start_time", "end_time")
    inlines = [CandidateInline]


@admin.register(Candidate)
class CandidateAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "party",
        "election",
    )
    search_fields = ("name", "party")
    list_filter = ("election",)


@admin.register(Vote)
class VoteAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "candidate",
        "election",
        "voted_at",
    )
    list_filter = ("election", "voted_at")


@admin.register(EmailVerification)
class EmailVerificationAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "is_verified",
    )
    list_filter = ("is_verified",)