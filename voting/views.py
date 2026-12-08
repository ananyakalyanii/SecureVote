from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import logout, authenticate, login
from django.contrib.auth.decorators import login_required
from django.db.models import Count
from django.utils import timezone
from django.core.mail import send_mail
from django.contrib import messages

from .models import (
    Vote,
    Candidate,
    Election,
    EmailVerification
)

from .forms import RegisterForm

import hashlib


# =========================================================
# HOME
# =========================================================

def home(request):

    return render(
        request,
        "home.html"
    )


# =========================================================
# VOTE HASH
# =========================================================

def encrypt_vote(data):

    return hashlib.sha256(
        str(data).encode()
    ).hexdigest()


# =========================================================
# EMAIL VERIFICATION
# CURRENTLY DISABLED
# =========================================================

def send_verification_email(user, token):

    link = (
        f"http://127.0.0.1:8000/"
        f"verify/{token}/"
    )

    send_mail(

        "SecureVote - Verify Your Email",

        f"""
Hello {user.username},

Welcome to SecureVote!

Thank you for registering on our secure online voting platform.

Please click the link below to verify your email address:

{link}

After verifying your email, you will be able to log in
and participate in SecureVote elections.

If you did not create this account, you can safely ignore this email.

Regards,
SecureVote Team
""",

        "your_email@gmail.com",

        [user.email],

        fail_silently=False
    )


# =========================================================
# VERIFY EMAIL
# CURRENTLY NOT USED
# =========================================================

def verify_email(request, token):

    verification = get_object_or_404(
        EmailVerification,
        token=token
    )

    verification.is_verified = True

    verification.save()

    return render(
        request,
        "success.html"
    )


# =========================================================
# REGISTER
# =========================================================

def register(request):

    if request.method == "POST":

        form = RegisterForm(
            request.POST
        )

        if form.is_valid():

            # Create user
            user = form.save()

            # =================================================
            # EMAIL VERIFICATION DISABLED
            # =================================================

            # token = uuid.uuid4()

            # EmailVerification.objects.create(
            #     user=user,
            #     token=token,
            #     is_verified=False
            # )

            # send_verification_email(
            #     user,
            #     token
            # )

            messages.success(
                request,
                "Registration successful! You can now login."
            )

            return redirect("login")

    else:

        form = RegisterForm()

    return render(
        request,
        "register.html",
        {
            "form": form
        }
    )


# =========================================================
# LOGIN
# =========================================================

def login_view(request):

    if request.method == "POST":

        username = request.POST.get(
            "username"
        )

        password = request.POST.get(
            "password"
        )

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:

            # =================================================
            # EMAIL VERIFICATION DISABLED
            # =================================================

            # verification = EmailVerification.objects.filter(
            #     user=user
            # ).first()

            # if verification and not verification.is_verified:
            #
            #     messages.warning(
            #         request,
            #         "Please verify your email before logging in."
            #     )
            #
            #     return redirect("login")

            login(
                request,
                user
            )

            return redirect(
                "dashboard"
            )

        else:

            messages.error(
                request,
                "Invalid username or password."
            )

    return render(
        request,
        "login.html"
    )


# =========================================================
# VOTE
# =========================================================

@login_required
def vote(request, election_id):

    # =========================================================
    # EMAIL VERIFICATION DISABLED
    # =========================================================

    # verification = EmailVerification.objects.filter(
    #     user=request.user
    # ).first()

    # if verification and not verification.is_verified:
    #
    #     messages.warning(
    #         request,
    #         "Please verify your email before voting."
    #     )
    #
    #     return redirect("login")

    # =========================================================
    # GET SELECTED ELECTION
    # =========================================================

    election = get_object_or_404(
        Election,
        id=election_id
    )

    # =========================================================
    # CHECK ELECTION STATUS
    # =========================================================

    current_time = timezone.now()

    if not (
        election.start_time
        <= current_time
        <= election.end_time
    ):

        return render(
            request,
            "election_closed.html"
        )

    # =========================================================
    # GET CANDIDATES
    # =========================================================

    candidates = Candidate.objects.filter(
        election=election
    )

    # =========================================================
    # CHECK ALREADY VOTED
    # =========================================================

    already_voted = Vote.objects.filter(
        user=request.user,
        election=election
    ).exists()

    if already_voted:

        return render(
            request,
            "already_voted.html"
        )

    # =========================================================
    # SUBMIT VOTE
    # =========================================================

    if request.method == "POST":

        candidate_id = request.POST.get(
            "candidate"
        )

        candidate = get_object_or_404(
            Candidate,
            id=candidate_id,
            election=election
        )

        # =====================================================
        # GENERATE VOTE HASH
        # =====================================================

        vote_hash = encrypt_vote(

            f"{request.user.id}-"
            f"{candidate.id}-"
            f"{election.id}"

        )

        # =====================================================
        # SAVE VOTE
        # =====================================================

        Vote.objects.create(

            user=request.user,

            election=election,

            candidate=candidate,

            vote_hash=vote_hash
        )

        messages.success(
            request,
            f"✅ Your vote for "
            f"{election.name} "
            f"has been submitted successfully."
        )

        return redirect(
            "dashboard"
        )

    # =========================================================
    # SHOW VOTING PAGE
    # =========================================================

    return render(
        request,
        "vote.html",
        {
            "candidates": candidates,
            "election": election
        }
    )





@login_required
def vote_elections(request):

    current_time = timezone.now()

    # ONLY ACTIVE ELECTIONS
    elections = Election.objects.filter(
        start_time__lte=current_time,
        end_time__gte=current_time
    ).order_by("start_time")

    return render(
        request,
        "vote_elections.html",
        {
            "elections": elections,
            "now": current_time
        }
    )

# =========================================================
# RESULTS
# =========================================================

def results(request):

    election = Election.objects.filter(

        end_time__lt=timezone.now()

    ).order_by(
        "-end_time"
    ).first()

    # =========================================================
    # NO COMPLETED ELECTION
    # =========================================================

    if not election:

        return render(

            request,

            "results.html",

            {
                "results": [],
                "winner": None
            }
        )

    # =========================================================
    # CALCULATE RESULTS
    # =========================================================

    results = Candidate.objects.filter(

        election=election

    ).annotate(

        total_votes=Count("vote")

    ).order_by(
        "-total_votes"
    )

    winner = results.first()

    return render(

        request,

        "results.html",

        {
            "results": results,

            "winner": winner,

            "election": election
        }
    )


# =========================================================
# LOGOUT
# =========================================================

def logout_view(request):

    logout(request)

    return redirect(
        "home"
    )


# =========================================================
# DASHBOARD
# =========================================================

@login_required
def dashboard(request):

    # =========================================================
    # BASIC STATISTICS
    # =========================================================

    total_votes = Vote.objects.count()

    total_candidates = Candidate.objects.count()

    current_time = timezone.now()

    # =========================================================
    # GET ALL ACTIVE ELECTIONS
    # =========================================================

    active_elections = Election.objects.filter(

        start_time__lte=current_time,

        end_time__gte=current_time

    ).order_by(
        "start_time"
    )

    # =========================================================
    # ELECTION STATUS
    # =========================================================

    if active_elections.exists():

        election_status = "Active"

    else:

        election_status = "No Active Election"

    # =========================================================
    # CHART DATA
    # =========================================================

    labels = []

    data = []

    for election in active_elections:

        candidates = Candidate.objects.filter(
            election=election
        )

        for candidate in candidates:

            labels.append(
                candidate.name
            )

            vote_count = Vote.objects.filter(

                candidate=candidate

            ).count()

            data.append(
                vote_count
            )

    # =========================================================
    # DASHBOARD
    # =========================================================

    return render(

        request,

        "dashboard.html",

        {
            "total_votes": total_votes,

            "total_candidates": total_candidates,

            "election_status": election_status,

            "active_elections": active_elections,

            "labels": labels,

            "data": data
        }
    )


# =========================================================
# ELECTIONS
# =========================================================

@login_required
def elections(request):

    elections = Election.objects.all().order_by(
        "start_time"
    )

    history = []

    current_time = timezone.now()

    # =========================================================
    # RESULTS HISTORY
    # =========================================================

    for election in elections:

        if election.end_time < current_time:

            winner = Candidate.objects.filter(

                election=election

            ).annotate(

                total_votes=Count("vote")

            ).order_by(
                "-total_votes"
            ).first()

            history.append(

                {
                    "election": election,

                    "winner": winner
                }

            )

    return render(

        request,

        "elections.html",

        {
            "elections": elections,

            "history": history,

            "now": current_time
        }
    )