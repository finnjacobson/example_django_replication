from django.conf import settings
from django.contrib.auth import get_user_model
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from webpush import send_user_notification
from webpush.models import PushInformation


def notifications_view(request):
    """
    Main view for notifications PWA app
    """
    webpush_settings = getattr(settings, "WEBPUSH_SETTINGS", {})
    vapid_public_key = webpush_settings.get("VAPID_PUBLIC_KEY", "")
    return render(request, "notifications/index.html", {
        "vapid_public_key": vapid_public_key,
    })


@csrf_exempt
@require_http_methods(["POST"])
def send_notification_view(request):
    """
    View to send push notifications to users
    Supports both form data and JSON requests
    """
    try:
        import json

        # Try to get data from JSON first, then from POST
        if request.content_type == 'application/json':
            try:
                data = json.loads(request.body)
            except json.JSONDecodeError:
                data = {}
        else:
            data = request.POST.dict()

        title = data.get("title", "")
        body = data.get("body", "")
        url = data.get("url", "/notifications/")
        user_id = data.get("user_id", None)

        if not title or not body:
            return JsonResponse({"success": False, "error": "Title and body are required"})

        payload = {
            "head": title,
            "body": body,
            "icon": "/static/notifications/pwa/icon.png",
            "url": url,
        }

        # Send to specific user if user_id provided
        if user_id:
            try:
                User = get_user_model()
                user = User.objects.get(pk=user_id)
            except User.DoesNotExist:
                return JsonResponse({"success": False, "error": f"User with id={user_id} does not exist"})

            try:
                if PushInformation.objects.filter(user=user).exists():
                    send_user_notification(user=user, payload=payload, ttl=1000)
                    return JsonResponse({"success": True, "message": f"Notification sent to user {user_id}"})
                else:
                    return JsonResponse({"success": False, "error": "User has no push subscription"})
            except Exception as e:
                return JsonResponse({"success": False, "error": str(e)})

        # Send to all subscribed users
        subscribed_users = (
            PushInformation.objects
            .select_related("user")
            .values_list("user_id", flat=True)
            .distinct()
        )

        if not subscribed_users:
            return JsonResponse({"success": False, "error": "No users with push subscription"})

        User = get_user_model()
        users = User.objects.filter(id__in=subscribed_users)

        sent = 0
        errors = []
        for user in users:
            try:
                send_user_notification(user=user, payload=payload, ttl=1000)
                sent += 1
            except Exception as e:
                errors.append({"user_id": user.id, "error": str(e)})

        return JsonResponse({
            "success": True,
            "message": f"Notifications sent to {sent} users",
            "errors": errors,
        })

    except Exception as e:
        return JsonResponse({"success": False, "error": str(e)})
