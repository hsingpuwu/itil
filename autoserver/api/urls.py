from django.urls import re_path
from api import views


urlpatterns = [
    re_path(r'^asset/',views.Asset.as_view() ),
    # re_path(r'^test/',views.Test.as_view() ),
]
