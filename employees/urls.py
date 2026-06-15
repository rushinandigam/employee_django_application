from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

urlpatterns = [
    # PHASE 7/8: dashboard is the home page ("/").
    path('', views.dashboard, name='dashboard'),

    # PHASE 4: list. PHASE 6: create must come BEFORE the <int:pk> route so that
    # "/employees/add/" isn't mistaken for an employee whose pk is "add".
    path('employees/', views.employee_list, name='employee_list'),
    path('employees/add/', views.employee_create, name='employee_create'),

    # PHASE 5: detail — <int:pk> captures the primary key from the URL.
    path('employees/<int:pk>/', views.employee_detail, name='employee_detail'),
    # PHASE 6: update + delete.
    path('employees/<int:pk>/edit/', views.employee_update, name='employee_update'),
    path('employees/<int:pk>/delete/', views.employee_delete, name='employee_delete'),

    # PHASE 9: authentication — Django ships ready-made Login/Logout views.
    path('login/', auth_views.LoginView.as_view(
        template_name='registration/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
]
