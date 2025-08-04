from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.http import StreamingHttpResponse
from django.contrib import messages
from django.views.decorators.gzip import gzip_page
import re
from django.http import JsonResponse
import numpy as np
import cv2
from dashboard.models import parkingslot
from django.http import HttpResponse
import threading
import time 

rtsp_url = "rtsp://admin:1234567890$ACE@192.168.1.65:554/Streaming/Channels/101"
cap = cv2.VideoCapture(rtsp_url)
cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)  # Optional: Reduce buffering delay
lock = threading.Lock()
slot_regions = {
            "Slot 1":  [610, 177, 729, 284],
            "Slot 2":  [811, 152, 935, 262],
            "Slot 3":  [1010, 128, 1144, 243],
            "Slot 4":  [1219, 110, 1357, 229],
            "Slot 5":  [615, 398, 743, 519],
            "Slot 6":  [821, 374, 954, 499],
            "Slot 7":  [1036, 359, 1176, 480],
            "Slot 8":  [1249, 333, 1389, 465],
            "Slot 9":  [1275, 584, 1412, 716],
            "Slot 10": [1057, 601, 1204, 733],
            "Slot 11": [834, 620, 981, 752],
            "Slot 12": [629, 638, 759, 760],
        }

def is_valid_password(password):
    return (
        len(password) >= 8 and
        re.search(r'[A-Za-z]', password) and
        re.search(r'\d', password)
    )

# Landing Page - index.html
def index(request):
    return render(request, 'dashboard/index.html')

#valid_password
def is_valid_password(password):
    return len(password) >= 8 and re.search(r'[A-Za-z]', password) and re.search(r'\d', password)
#signup
def signup(request):
    if request.method == 'POST':
        fullname = request.POST.get('fullname', '').strip()
        username = request.POST.get('username', '').strip()
        mobile = request.POST.get('phone', '').strip()
        vehicle_number = request.POST.get('vehicle', '').strip()
        password = request.POST.get('password', '')
        password2 = request.POST.get('password2', '')

        # Basic validation
        if not re.fullmatch(r'\d{10}', mobile):
            return render(request, 'dashboard/signup.html', {'error': 'Mobile number must be exactly 10 digits.'})
        if password != password2:
            return render(request, 'dashboard/signup.html', {'error': 'Passwords do not match.'})
        if not is_valid_password(password):
            return render(request, 'dashboard/signup.html', {'error': 'Password must contain letters and digits, min 8 chars.'})
        if User.objects.filter(username=username).exists():
            return render(request, 'dashboard/signup.html', {'error': 'Username already taken.'})
        if User.objects.filter(first_name=mobile).exists():
            return render(request, 'dashboard/signup.html', {'error': 'Mobile number already registered.'})

        # Create user
        user = User.objects.create_user(username=username)
        user.set_password(password)
        user.first_name = mobile
        user.last_name = fullname
        user.save()


        messages.success(request, "Account created! Please login.")
        return redirect('dashboard:login')

    return render(request, 'dashboard/signup.html')

# Login
def custom_login(request):
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        if not username or not password:
            return render(request, 'dashboard/login.html', {'error': 'Username and password required.'})

        # Hardcoded admin login
        if username == 'admin' and password == 'admin321':
            user, created = User.objects.get_or_create(
                username='admin',
                defaults={'is_superuser': True, 'is_staff': True}
            )
            if created:
                user.set_password('admin321')
                user.save()
            login(request, user)
            return redirect('dashboard:admin_dashboard')  # <- FIXED

        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            if user.is_superuser:
                return redirect('dashboard:admin_dashboard')  # <- FIXED
            else:
                return redirect('dashboard:user_dashboard')   # <- FIXED
        else:
            return render(request, 'dashboard/login.html', {'error': 'Incorrect username or password.'})

    return render(request, 'dashboard/login.html')

# Logout
def custom_logout(request):
    logout(request)
    return redirect('dashboard:index')

# User Dashboard
@login_required(login_url='login')
def user_dashboard(request):
    if request.user.is_superuser:
        return redirect('dashboard/admin_dashboard')
    available_slots = parkingslot.objects.filter(status='available')
    return render(request, 'dashboard/user_dashboard.html', {'available_slots': available_slots})



# Admin Dashboard
@login_required(login_url='login')
def admin_dashboard(request):
    if not request.user.is_superuser:
        return redirect('dashboard:user_dashboard')

    slots = parkingslot.objects.all()
    booked_count = parkingslot.objects.filter(status='booked').count()
    occupied_count = parkingslot.objects.filter(status='occupied').count()
    available_count = parkingslot.objects.filter(status='available').count()

    context = {
        'slots': slots,
        'booked_count': booked_count,
        'occupied_count': occupied_count,
        'available_count': available_count,
    }
    return render(request, 'dashboard/admin_dashboard.html', context)


# Booking view (used by both admin and user if needed)
@login_required(login_url='login')
def book_slot(request):
    print("Book Slot View Called")
    print("POST received")
    print(f"POST Data: {request.POST}")

    available_slots = parkingslot.objects.filter(status='available')
    
    if request.method == 'POST':
        slot_id = request.POST.get('slot_id')
        slot = get_object_or_404(parkingslot, id=slot_id)

        customer_name = request.POST.get('customer_name', '').strip()
        customer_phone = request.POST.get('customer_phone', '').strip()
        vehicle_number = request.POST.get('vehicle_number', '').strip()

        if not customer_name or not customer_phone or not vehicle_number:
            messages.error(request, "All fields required.")
            return redirect('dashboard:booking_admin')

        if slot.status != 'available':
            messages.error(request, f"Slot {slot.slot_number} is no longer available.")
            return redirect('dashboard:booking_admin')

        # Update the slot
        slot.status = 'booked'
        slot.customer_fullname = customer_name
        slot.customer_phone = customer_phone
        slot.vehicle_number = vehicle_number
        slot.user = request.user
        slot.save()

        messages.success(request, f"Slot {slot.slot_number} booked successfully.")
        return redirect('dashboard:booking_admin' if request.user.is_superuser else 'dashboard:user_dashboard')

    return render(request, 'dashboard/admin_booking.html', {'available_slots': available_slots})

# Database View for Admin
@login_required(login_url='login')
def database_view(request):
    if not request.user.is_superuser:
        return redirect('dashboard:user_dashboard')
    
    users = User.objects.all()
    slots = parkingslot.objects.all()

    available_count = parkingslot.objects.filter(status='available').count()
    booked_count = parkingslot.objects.filter(status='booked').count()
    occupied_count = parkingslot.objects.filter(status='occupied').count()

    context = {
        'users': users,
        'slots': slots,
        'available_count': available_count,
        'booked_count': booked_count,
        'occupied_count': occupied_count,
    }
    return render(request, 'dashboard/database_view.html', context)

# Live View for Admin and User
@login_required(login_url='login')
def live_view(request):
    return render(request, 'dashboard/live_view.html')

scale_x = 640 / 72
scale_y = 480 / 54


def detect_slot_status_and_update_db(frame):
    print("Running slot detection...")

    frame_gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    threshold = 50
    min_occupy_pixels = 500  # You can adjust this based on your camera quality

    for slot_name, (x1, y1, x2, y2) in slot_regions.items():
        slot_img = frame_gray[y1:y2, x1:x2]
        _, binary = cv2.threshold(slot_img, threshold, 255, cv2.THRESH_BINARY_INV)
        white_pixels = cv2.countNonZero(binary)

        print(f"Slot: {slot_name}, White pixels: {white_pixels}")

        try:
            slot = parkingslot.objects.get(slot_number__iexact=slot_name)
            is_booked = slot.status.strip().lower() == 'booked'
            previous_status = slot.status

            if white_pixels > min_occupy_pixels:
                slot.status = 'parked'  # Vehicle present (parked overrides everything)
            else:
                if is_booked:
                    slot.status = 'booked'  # Keep as booked if no car but user has booked it
                else:
                    slot.status = 'Available'   # Not booked, no vehicle
            slot.save()

            print(f"[UPDATED] {slot_name}: {slot.status} | changed: {previous_status != slot.status}")

        except parkingslot.DoesNotExist:
            print(f"[ERROR] Slot {slot_name.upper()} does not exist in the database!")
            continue
        
def gen_frames():
    frame_count = 0

    while True:
        with lock:
            success, frame = cap.read()
        if not success:
            continue

        height, width = frame.shape[:2]

        # Define scale factors if needed (not used in this version but available for dynamic grid scaling)
        scale_x = width / 72
        scale_y = height / 54

        print(f"[DEBUG] Frame shape: {frame.shape}")  # Show resolution info

        # Run detection logic (updates database status per slot)
        detect_slot_status_and_update_db(frame)

        available_count = 0

        # Draw each slot with its status from the DB
        for slot_name, (x1, y1, x2, y2) in slot_regions.items():
            try:
                slot = parkingslot.objects.get(slot_number__iexact=slot_name)
                status = slot.status.strip().lower()

                if status == 'booked':
                    color = (0, 255, 255)  # Yellow
                elif status == 'occupied':
                    color = (0, 0, 255)    # Red
                elif status == 'available':
                    color = (0, 255, 0)    # Green
                    available_count += 1
                else:
                    color = (255, 255, 255)  # Unknown status

                cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
                cv2.putText(frame, f"{slot_name} - {status.capitalize()}",
                            (x1, y1 - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)

                print(f"[DRAW] {slot_name}: {status} at ({x1},{y1})→({x2},{y2})")

            except Exception as e:
                print(f"[ERROR] DB slot fetch for {slot_name}: {e}")
                cv2.rectangle(frame, (x1, y1), (x2, y2), (255, 255, 255), 1)
                cv2.putText(frame, slot_name, (x1, y1 - 5),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)
                continue

        # Show available slots
        cv2.putText(frame, f"Available: {available_count}/{len(slot_regions)}",
                    (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)

        # Debug snapshot every 100 frames
        if frame_count % 100 == 0:
            cv2.imwrite(f"debug_frame_{frame_count}.jpg", frame)
        frame_count += 1

        # Resize for streaming and encode
        frame = cv2.resize(frame, (640, 480))
        ret, buffer = cv2.imencode('.jpg', frame)
        frame_bytes = buffer.tobytes()

        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')

        
@login_required(login_url='login')
def snapshot(request):
    cap = cv2.VideoCapture(rtsp_url)
    success, frame = cap.read()
    cap.release()

    if not success:
        return HttpResponse("Failed to capture frame", status=503)

    frame = cv2.resize(frame, (640, 480))  # Resize to reduce load
    ret, buffer = cv2.imencode('.jpg', frame)
    return HttpResponse(buffer.tobytes(), content_type='image/jpeg')

@gzip_page
@login_required(login_url='login')
def live_feed(request):
    return StreamingHttpResponse(gen_frames(), content_type='multipart/x-mixed-replace; boundary=frame')

def contact(request):
    return render(request, 'dashboard/contact.html')


# views.py
@login_required(login_url='login')
def booking_page(request):
    print("User Book Slot View Called")
    print(f"POST Data: {request.POST}")

    # Fetch available slots for user
    available_slots = parkingslot.objects.filter(status='available')

    if request.method == 'POST':
        slot_id = request.POST.get('slot_id')
        slot = get_object_or_404(parkingslot, id=slot_id)

        customer_name = request.POST.get('customer_name', '').strip()
        customer_phone = request.POST.get('customer_phone', '').strip()
        vehicle_number = request.POST.get('vehicle_number', '').strip()

        # Validate fields
        if not customer_name or not customer_phone or not vehicle_number:
            messages.error(request, "All fields are required.")
            return redirect('dashboard:booking')  # change to your user booking URL name

        # Check if slot is still available
        if slot.status != 'available':
            messages.error(request, f"Sorry, slot {slot.slot_number} is no longer available.")
            return redirect('dashboard:booking')

        # Update the slot with user info
        slot.status = 'booked'
        slot.customer_fullname = customer_name
        slot.customer_phone = customer_phone
        slot.vehicle_number = vehicle_number
        slot.user = request.user  # link the booking to the logged-in user
        slot.save()

        messages.success(request, f"You have successfully booked slot {slot.slot_number}.")
        return redirect('dashboard:user_dashboard')  # Redirect user to their dashboard or confirmation page

    # GET: show booking form with available slots
    return render(request, 'dashboard/booking.html', {'available_slots': available_slots})

@login_required(login_url='login')
def booking_admin(request):
    if not request.user.is_superuser:
        return redirect('dashboard:user_dashboard')

    slots = parkingslot.objects.all()
    return render(request, 'dashboard/admin_booking.html', {'slots': slots})

#connectionwith_ESP32
@login_required(login_url='login')
def get_slot_status(request):
    slots = parkingslot.objects.order_by('slot_number')
    status_list = [slot.status for slot in slots]
    return JsonResponse({"slots": status_list})

