from django.http import HttpResponseNotAllowed
from django.shortcuts import render, get_object_or_404
from django.views.decorators.http import require_http_methods

from .doctors import DOCTORS, DEPARTMENTS
from .forms import EnquiryForm


def home(request):
    available_count = sum(1 for doctor in DOCTORS if doctor["available"])
    context = {
        "doctors": DOCTORS,
        "available_count": available_count,
        "departments": DEPARTMENTS,
    }
    return render(request, "clinic/home.html", context)


def doctor_list(request):
    # Search values are read from the URL query string: ?q=Rafiq&specialization=Skin
    query = request.GET.get("q", "").strip()
    specialization = request.GET.get("specialization", "").strip()

    filtered_doctors = DOCTORS

    if query:
        filtered_doctors = [
            doctor for doctor in filtered_doctors
            if query.casefold() in doctor["name"].casefold()
        ]

    if specialization:
        filtered_doctors = [
            doctor for doctor in filtered_doctors
            if specialization.casefold() in doctor["specialization"].casefold()
        ]

    return render(request, "clinic/doctor_list.html", {
        "doctors": filtered_doctors,
        "query": query,
        "specialization": specialization,
        "departments": DEPARTMENTS,
    })


def department_doctors(request, department):
    # Convert URL hyphens to spaces so /department/Medicine-Department/ works.
    selected_department = department.replace("-", " ").strip()
    matching_doctors = [
        doctor for doctor in DOCTORS
        if doctor["department"].casefold() == selected_department.casefold()
    ]

    if not matching_doctors:
        from django.http import Http404
        raise Http404("Department not found")

    return render(request, "clinic/department.html", {
        "doctors": matching_doctors,
        "department": matching_doctors[0]["department"],
    })


def doctor_detail(request, doctor_id):
    doctor = next((item for item in DOCTORS if item["id"] == doctor_id), None)
    if doctor is None:
        from django.http import Http404
        raise Http404("Doctor not found")
    return render(request, "clinic/doctor_detail.html", {"doctor": doctor})


def about(request):
    return render(request, "clinic/about.html")


@require_http_methods(["GET", "POST"])
def enquiry(request):
    if request.method == "POST":
        form = EnquiryForm(request.POST)
        if form.is_valid():
            # The task asks for a suitable response. This demo validates and confirms;
            # it does not store the enquiry or send an email.
            return render(request, "clinic/enquiry_success.html", {
                "name": form.cleaned_data["name"],
            })
    else:
        form = EnquiryForm()

    return render(request, "clinic/enquiry.html", {"form": form})
