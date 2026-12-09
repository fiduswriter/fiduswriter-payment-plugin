import datetime
from httpx import AsyncClient

from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, HttpResponse, HttpResponseForbidden
from django.contrib.auth import get_user_model
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from base.decorators import ajax_required
from .models import Customer
from .validate import validate_webhook_request


@require_POST
@ajax_required
def get_paddle_info(request):
    response = {}
    if getattr(settings, "PADDLE_SANDBOX", False) is True:
        response["sandbox"] = True
    vendor_id = getattr(settings, "PADDLE_VENDOR_ID", None)
    monthly_plan_id = getattr(settings, "PADDLE_MONTHLY_PLAN_ID", None)
    six_months_plan_id = getattr(settings, "PADDLE_SIX_MONTHS_PLAN_ID", None)
    annual_plan_id = getattr(settings, "PADDLE_ANNUAL_PLAN_ID", None)
    if not all(
        [
            vendor_id,
            monthly_plan_id,
            six_months_plan_id,
            annual_plan_id,
        ]
    ):
        # Paddle is not configured. The frontend renders the pricing page
        # without prices instead of failing.
        response["configured"] = False
        return JsonResponse(response, status=200)
    response["configured"] = True
    response["vendor_id"] = vendor_id
    response["monthly_plan_id"] = monthly_plan_id
    response["six_months_plan_id"] = six_months_plan_id
    response["annual_plan_id"] = annual_plan_id
    return JsonResponse(response, status=200)


@login_required
@require_POST
@ajax_required
def get_subscription_details(request):
    response = {}
    response["staff"] = request.user.is_staff
    customer = Customer.objects.filter(user=request.user).first()
    if customer:
        if (
            customer.cancelation_date is None
            or customer.cancelation_date > datetime.date.today()
        ):
            response["subscribed"] = customer.subscription_type
            response["status"] = customer.status
            response["cancel_url"] = customer.cancel_url
            response["update_url"] = customer.update_url
            if customer.cancelation_date:
                response["subscription_end"] = customer.cancelation_date
        else:
            response["subscribed"] = False
            customer.delete()
    else:
        response["subscribed"] = False
    return JsonResponse(response, status=200)


@login_required
@require_POST
async def update_subscription(request):
    user = await request.auser()
    customer = await Customer.objects.filter(user=user).afirst()
    if not customer:
        return HttpResponseForbidden()
    data = {
        "plan_id": request.JSON["plan_id"],
        "vendor_id": getattr(settings, "PADDLE_VENDOR_ID", ""),
        "vendor_auth_code": getattr(settings, "PADDLE_API_KEY", ""),
        "subscription_id": customer.subscription_id,
    }
    headers = {"Content-Type": "application/x-www-form-urlencoded"}
    paddle_api_url = getattr(settings, "PADDLE_API_URL", None)
    if not paddle_api_url:
        if (
            hasattr(settings, "PADDLE_SANDBOX")
            and settings.PADDLE_SANDBOX is True
        ):
            domain = "sandbox-vendors.paddle.com"
        else:
            domain = "vendors.paddle.com"
        paddle_api_url = f"https://{domain}/api/2.0/subscription/users/update"
    async with AsyncClient(timeout=40) as client:
        response = await client.post(
            paddle_api_url,
            headers=headers,
            data=data,
        )
    return HttpResponse(response.content, status=response.status_code)


@csrf_exempt
@require_POST
def webhook(request):
    status = 200
    if not validate_webhook_request(request.POST):
        status = 403
        return JsonResponse({}, status=status)
    alert_name = request.POST["alert_name"]
    if alert_name not in [
        "subscription_created",
        "subscription_updated",
        "subscription_cancelled",
    ]:
        return JsonResponse({}, status=status)
    User = get_user_model()
    user_id = int(request.POST["passthrough"])
    user = User.objects.filter(id=user_id).first()
    if not user:
        return JsonResponse({}, status=status)
    subscription_plan_id = int(request.POST["subscription_plan_id"])
    known_plan_ids = [
        getattr(settings, "PADDLE_MONTHLY_PLAN_ID", None),
        getattr(settings, "PADDLE_SIX_MONTHS_PLAN_ID", None),
        getattr(settings, "PADDLE_ANNUAL_PLAN_ID", None),
    ]
    if subscription_plan_id not in known_plan_ids:
        return JsonResponse({}, status=status)
    if alert_name == "subscription_created":
        # Delete old customers, if any
        Customer.objects.filter(user=user).delete()
        # Then create a new customer
        customer = Customer(
            user=user, subscription_id=request.POST["subscription_id"]
        )
    else:
        customer = Customer.objects.filter(
            user=user, subscription_id=request.POST["subscription_id"]
        ).first()
        if not customer:
            return JsonResponse({}, status=status)
    customer.status = request.POST["status"]
    if alert_name == "subscription_updated":
        customer.unit_price = request.POST["new_unit_price"]
    else:
        customer.unit_price = request.POST["unit_price"]
    customer.currency = request.POST["currency"]
    customer.subscription_plan_id = request.POST["subscription_plan_id"]
    if alert_name == "subscription_cancelled":
        customer.cancelation_date = request.POST["cancellation_effective_date"]
    else:
        customer.cancel_url = request.POST["cancel_url"]
        customer.update_url = request.POST["update_url"]
    if int(customer.subscription_plan_id) == getattr(
        settings, "PADDLE_ANNUAL_PLAN_ID", None
    ):
        customer.subscription_type = "annual"
    elif int(customer.subscription_plan_id) == getattr(
        settings, "PADDLE_SIX_MONTHS_PLAN_ID", None
    ):
        customer.subscription_type = "sixmonths"
    else:
        customer.subscription_type = "monthly"
    customer.save()
    return JsonResponse({}, status=status)
