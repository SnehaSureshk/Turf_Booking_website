from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from datetime import date
from django.utils import timezone
from .models import Booking, Profile


# ---------- SIGNUP ----------
def signup_view(request):
    if request.method == "POST":
        name = request.POST.get("name")
        email = request.POST.get("email")
        phone = request.POST.get("phone")
        password = request.POST.get("password")
        password2 = request.POST.get("password2")

        if password != password2:
            messages.error(request, "Passwords do not match")
            return redirect("signup")

        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already registered")
            return redirect("signup")

        user = User.objects.create_user(
            username=email,
            email=email,
            password=password,
            first_name=name
        )

        profile, _ = Profile.objects.get_or_create(user=user)
        profile.phone = phone
        profile.save()

        messages.success(request, "Signup successful! Please login.")
        return redirect("login")

    return render(request, "signup.html")


# ---------- LOGIN ----------
def login_view(request):
    if request.method == "POST":
        email = request.POST.get("email")
        password = request.POST.get("password")

        try:
            user_obj = User.objects.get(email=email)
            user = authenticate(
                request,
                username=user_obj.username,
                password=password
            )
        except User.DoesNotExist:
            user = None

        if user:
            login(request, user)

            if user.is_staff:
                return redirect("admin_dashboard")

            return redirect("home")

        messages.error(request, "Invalid email or password")
        return redirect("login")

    return render(request, "login.html")


# ---------- LOGOUT ----------
def logout_view(request):
    logout(request)
    return redirect("login")


# ---------- HOME ----------
@login_required(login_url="login")
def home_view(request):
    return render(request, "home.html")


# ---------- AUTO UPDATE BOOKING STATUS ----------
def update_booking_status():
    Booking.objects.filter(
        date__lt=date.today(),
        status="upcoming"
    ).update(status="completed")


# ---------- BOOK SLOT ----------
@login_required(login_url="login")
def book_view(request):
    slots = [
        "05:00pm-06:00pm", "06:00pm-07:00pm",
        "07:00pm-08:00pm", "08:00pm-09:00pm",
        "09:00pm-10:00pm", "10:00pm-11:00pm",
    ]

    if request.method == "POST":
        try:
            booking_date = date.fromisoformat(request.POST.get("date"))
        except Exception:
            messages.error(request, "Invalid date")
            return redirect("book")

        slot = request.POST.get("slot")
        payment_method = request.POST.get("payment_method")

        if booking_date < date.today():
            messages.error(request, "Only today or future dates allowed")
            return redirect("book")

        if Booking.objects.filter(date=booking_date, slot=slot).exists():
            messages.error(request, "Slot already booked")
            return redirect("book")

        Booking.objects.create(
            user=request.user,
            date=booking_date,
            slot=slot,
            payment_method=payment_method,
            status="upcoming"
        )

        messages.success(request, f"Slot booked successfully ({payment_method})")
        return redirect("book")

    bookings = (
        Booking.objects.all().order_by("-date")
        if request.user.is_staff
        else Booking.objects.filter(user=request.user).order_by("-date")
    )

    return render(request, "book.html", {
        "slots": slots,
        "today": date.today(),
        "all_bookings": bookings
    })


# ---------- AJAX SLOT LOADER ----------
@login_required(login_url="login")
def get_slots_ajax(request):
    booking_date = request.GET.get("date")

    booked = list(
        Booking.objects.filter(date=booking_date)
        .values_list("slot", flat=True)
    )

    return JsonResponse({"booked": booked})


# ---------- USER: REQUEST CANCELLATION ----------
@login_required(login_url="login")
def cancel_booking(request, id):
    booking = get_object_or_404(
        Booking,
        id=id,
        user=request.user,
        status="upcoming"
    )

    if booking.cancellation_status in ["none", "rejected"]:
        booking.cancellation_status = "requested"
        booking.save()
        messages.success(request, "Cancellation request sent to admin")
    else:
        messages.warning(request, "Cancellation request already pending")

    return redirect("book")


# ---------- ADMIN DASHBOARD ----------
@staff_member_required(login_url="login")
def admin_dashboard(request):

    Booking.objects.filter(
        date__lt=timezone.now().date(),
        status="upcoming"
          ).update(status="completed")

    bookings = Booking.objects.select_related("user").order_by("-date")

    if request.method == "POST":
        booking_id = request.POST.get("booking_id")
        action = request.POST.get("action")

        booking = get_object_or_404(Booking, id=booking_id)

        if action == "accept":
            booking.cancellation_status = "accepted"
            booking.status = "cancelled"
            booking.save()
            messages.success(request, "Cancellation approved")

        elif action == "reject":
            booking.cancellation_status = "rejected"
            booking.save()
            messages.info(request, "Cancellation rejected")

        return redirect("admin_dashboard")

    return render(request, "admin_dashboard.html", {
        "bookings": bookings
    })


# ---------- PROFILE ----------
@login_required(login_url="login")
def profile_view(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)

    if request.method == "POST":
        phone = request.POST.get("phone")

        if phone:
            profile.phone = phone
            profile.save()
            messages.success(request, "Phone number updated successfully")
        else:
            messages.error(request, "Phone number cannot be empty")

        return redirect("profile")

    return render(request, "profile.html", {
        "profile": profile
    })


# ---------- MY BOOKINGS ----------
@login_required(login_url="login")
def my_bookings(request):
    bookings = Booking.objects.filter(
        user=request.user
    ).order_by("-date", "-slot")

    return render(request, "my_bookings.html", {
        "bookings": bookings
    })
