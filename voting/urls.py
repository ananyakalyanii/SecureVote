from django.urls import path
from . import views


urlpatterns = [

    # Home
    path(
        '',
        views.home,
        name='home'
    ),

    # Authentication
    path(
        'register/',
        views.register,
        name='register'
    ),

    path(
        'login/',
        views.login_view,
        name='login'
    ),

    path(
        'logout/',
        views.logout_view,
        name='logout'
    ),

    # Dashboard
    path(
        'dashboard/',
        views.dashboard,
        name='dashboard'
    ),

   # Sidebar Vote page
    path(
        "vote/",
        views.vote_elections,
        name="vote_elections"
    ),
    
    # Voting
    path(
        'vote/<int:election_id>/',
        views.vote,
        name='vote'
    ),

    # Results
    path(
        'results/',
        views.results,
        name='results'
    ),

    # Elections
    path(
        'elections/',
        views.elections,
        name='elections'
    ),

    # Email verification
    path(
        'verify/<uuid:token>/',
        views.verify_email,
        name='verify_email'
    ),
]