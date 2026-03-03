import json
from datetime import datetime, time as dtime, timedelta

from django.db import IntegrityError
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_http_methods

from .models import Booking

SLOT_START = dtime(9, 0)
SLOT_END = dtime(20, 0)
SLOT_STEP_MIN = 30

def _generate_slots():
    slots = []
    t = datetime.combine(datetime.today(), SLOT_START)
    end = datetime.combine(datetime.today(), SLOT_END)
    while t <= end:
        slots.append(t.time().strftime("%H:%M"))
        t += timedelta(minutes=SLOT_STEP_MIN)
    return slots

def home(request):
    bookings = Booking.objects.all()[:30]
    return render(request, "index.html", {"bookings": bookings, "slots": _generate_slots()})

@require_http_methods(["GET", "POST"])
def bookings_api(request):
    if request.method == "GET":
        data = list(
            Booking.objects.values("id", "name", "phone", "service", "date", "time", "created_at")[:50]
        )
        return JsonResponse({"ok": True, "bookings": data})

    # POST
    try:
        payload = json.loads(request.body.decode("utf-8"))
    except Exception:
        return JsonResponse({"ok": False, "message": "Invalid JSON"}, status=400)

    name = (payload.get("name") or "").strip()
    phone = (payload.get("phone") or "").strip()
    service = (payload.get("service") or "").strip()
    date_str = (payload.get("date") or "").strip()   # YYYY-MM-DD
    time_str = (payload.get("time") or "").strip()   # HH:MM

    if not (name and phone and service and date_str and time_str):
        return JsonResponse({"ok": False, "message": "Fill all details."}, status=400)

    # parse date/time
    try:
        d = datetime.strptime(date_str, "%Y-%m-%d").date()
        t = datetime.strptime(time_str, "%H:%M").time()
    except ValueError:
        return JsonResponse({"ok": False, "message": "Invalid date/time format."}, status=400)

    # enforce slot range
    if t < SLOT_START or t > SLOT_END:
        return JsonResponse({"ok": False, "message": "Select time between 09:00 and 20:00."}, status=400)

    try:
        b = Booking.objects.create(name=name, phone=phone, service=service, date=d, time=t)
    except IntegrityError:
        # slot already booked
        # suggest next 5 available slots same day
        taken = set(
            Booking.objects.filter(date=d).values_list("time", flat=True)
        )
        suggestions = []
        for s in _generate_slots():
            st = datetime.strptime(s, "%H:%M").time()
            if st not in taken:
                suggestions.append(s)
            if len(suggestions) == 5:
                break

        return JsonResponse(
            {
                "ok": False,
                "message": f"⚠ This slot ({date_str} {time_str}) is already booked. Choose another time.",
                "suggestions": suggestions,
            },
            status=409,
        )

    return JsonResponse(
        {
            "ok": True,
            "message": f"✅ Booking Confirmed for {b.name} ({b.phone}) - {b.service} on {b.date} at {b.time.strftime('%H:%M')}",
            "booking": {
                "id": b.id,
                "name": b.name,
                "phone": b.phone,
                "service": b.service,
                "date": b.date.isoformat(),
                "time": b.time.strftime("%H:%M"),
            },
        }
    )