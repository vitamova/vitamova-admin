from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_safe

import db


@never_cache
@require_safe
@staff_member_required(login_url="login")
def home(request):
    with db.User() as users:
        context = users.summary()
        context["top_users"] = users.top()
    return render(request, "home.html", context)
