from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.conf import settings
from rest_framework.permissions import BasePermission
from company.services.EmployeesService import update_employee_parameters


# Простейшая токен-защита
class TokenAuthPermission(BasePermission):
    def has_permission(self, request, view):
        token = request.headers.get("Authorization")
        return token == f"Token {settings.EXTERNAL_API_TOKEN}"


class EmployeeDataAPIView(APIView):
    permission_classes = [TokenAuthPermission]

    def post(self, request, *args, **kwargs):
        data = request.data
        employee_id = data.get("employee_id")
        parameters = data.get("parameters")

        if not employee_id or not isinstance(parameters, list):
            return Response({"error": "Invalid data"}, status=status.HTTP_400_BAD_REQUEST)

        response = update_employee_parameters(employee_id=employee_id, parameters=parameters)
        if response:
            return Response({"status": "partial_error", "errors": response}, status=status.HTTP_200_OK)

        return Response({"status": "ok"}, status=status.HTTP_200_OK)


"""
curl -X POST http://localhost:8000/api/external/employee/ \
  -H "Authorization: Token 123-supersecrettoken-321" \
  -H "Content-Type: application/json" \
  -d '{
      "employee_id": 25973,
      "parameters": [
        {"name": "job_title", "value": "CRWB-test"},
        {"name": "DOB", "value": "04/18/2018"}
      ]
    }'

"""
