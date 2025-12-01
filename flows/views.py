import json

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from .flow_manager import FlowManager


@csrf_exempt
def execute_flow_view(request):
    if request.method != "POST":
        return JsonResponse({"detail": "Method not allowed"}, status=405)

    try:
        body = request.body.decode("utf-8")
        payload = json.loads(body)
    except json.JSONDecodeError:
        return JsonResponse({"detail": "Invalid JSON body"}, status=400)

    flow_definition = payload.get("flow")
    if not flow_definition:
        return JsonResponse({"detail": "Missing 'flow' key in request body"}, status=400)

    manager = FlowManager(flow_definition)
    result = manager.run()
    return JsonResponse(result, status=200)
