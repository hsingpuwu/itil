from django.urls import re_path
from web import views

# include('web.urls', namespace='web') 要求被包含的 urls 模块自己声明 app_name（Django 2.0 起）
app_name = 'web'

urlpatterns = [
    re_path(r'^$', views.index, name='index'),
    re_path(r'^index/$', views.index, name='index'),


    # 主机
    # re_path(r'^server_list/$', views.server_list, name='server_list'),
    # re_path(r'^server_add/$', views.server_change, name='server_add'),
    # re_path(r'^server_edit/(\d+)/$', views.server_change, name='server_edit'),
    # re_path(r'^server_detail/(\d+)/$', views.server_detail, name='server_detail'),
    # re_path(r'^server_record/(\d+)/$', views.server_record, name='server_record'),
]
