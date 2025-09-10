from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.hashers import make_password
import json
from .utils import create_instance , get_all_instances , get_instance , update_instance , delete_instance
from .models import CustomUser, Student
from django.apps import apps


@csrf_exempt
def create_user(request):
    if request.method == "POST":
        data = json.loads(request.body.decode("utf-8"))

        # 1️⃣ Extract user_data
        data = data.get('data')
        user_data = {
            "username": data.get("username"),
            "password": make_password(data.get("password")),
            "email": data.get("email", ""),
            "first_name": data.get("first_name", ""),
            "last_name": data.get("last_name", ""),
            "role": data.get("role", "student"),
        }

        # Remove user keys from data so only profile-specific fields remain
        for key in ["username", "password", "email", "first_name", "last_name", "role"]:
            data.pop(key, None)

        # 2️⃣ Create User
        user_resp = create_instance(CustomUser, user_data)

        try:
            model_name = user_data["role"].capitalize()  # e.g. "student" → "Student"
            profile_model = apps.get_model("superadmin", model_name)

            # Remaining `data` is profile-specific
            profile_resp = create_instance(profile_model, {**data, "user_id": user_resp["id"]})

        except LookupError:
            return JsonResponse({"error": f"No model found for role: {user_data['role']}"}, status=400)

        return JsonResponse({
            "message": f"{model_name} created successfully",
            "user": user_resp,
            "profile": profile_resp
        })

    return JsonResponse({"error": "Invalid request"}, status=400)


@csrf_exempt
def adddata(request):
    if request.method == "POST":
        data = json.loads(request.body.decode("utf-8"))
        table = apps.get_model('superadmin',data.get('table'))
        user_data = data.get('data')
        user_resp = create_instance(table, user_data)
        return JsonResponse({"user": user_resp})
    return JsonResponse({"error": "Invalid request"}, status=400)








@csrf_exempt
def getdata(request):
    if request.method == "POST":
        data = json.loads(request.body.decode("utf-8"))
        table = apps.get_model('superadmin',data.get('table'))
        users = get_all_instances(table)
        return JsonResponse({"users": users})
    return JsonResponse({"error": "Invalid request"}, status=400)


# Additional CRUD operations can be added similarly

@csrf_exempt
def editdata(request):
    if request.method == "POST":
        data = json.loads(request.body.decode("utf-8"))
        table = apps.get_model('superadmin', data.get('table'))
        filters = data.get("filters", {})
        new_data = data.get("data", {})
        updated = update_instance(table, filters, new_data)
        if updated:
            return JsonResponse({"updated": updated})
        return JsonResponse({"error": "No matching record"}, status=404)


@csrf_exempt
def deletedata(request):
    if request.method == "POST":
        data = json.loads(request.body.decode("utf-8"))
        table = apps.get_model('superadmin', data.get('table'))
        filters = data.get("filters", {})
        deleted_count = delete_instance(table, **filters)
        if deleted_count > 0:
            return JsonResponse({"deleted_count": deleted_count})
        return JsonResponse({"error": "No matching record"}, status=404)


@csrf_exempt
def filterdata(request):
    if request.method == "POST":
        data = json.loads(request.body.decode("utf-8"))
        table = apps.get_model('superadmin', data.get('table'))
        filters = data.get("filters", {})   # {"role": "student"}
        results = get_instance(table, **filters)
        return JsonResponse({"results": results})
    return JsonResponse({"error": "Invalid request"}, status=400)
