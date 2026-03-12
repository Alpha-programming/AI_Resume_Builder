from django.shortcuts import redirect

def home(request):
    # If logged in → dashboard, else → login (or landing page later)
    if request.user.is_authenticated:
        return redirect("dashboard")
    return redirect("login")