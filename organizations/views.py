from django.shortcuts import render

# Create your views here.
def home(request):
    return render(request, "home.html")

def organization_structure(request):
    # Nanti data struktur organisasi akan dikirim ke sini
    return render(request, "organizations/structure.html")

def member_management(request):
    # Nanti data 55 anggota dummy akan dikirim ke sini
    return render(request, "organizations/members.html")