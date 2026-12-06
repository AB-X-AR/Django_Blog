
from django.urls import path, include
from django.contrib.auth import views as auth_views
from . import views as v

app_name = 'daytoday'

urlpatterns = [
    path('', v.home, name="home"),
    path('login/', auth_views.LoginView.as_view(
        template_name='daytoday/login.html',
        next_page='daytoday:home',
    ), name='login'),
    path('logout/', auth_views.LogoutView.as_view(
        next_page='daytoday:login',
    ), name='logout'),
    path('', include('django.contrib.auth.urls')), #LOGIN, LOGOUT, PASSWORD CHANGING, PASSWORD RESET, PASSWORD RESET CONFIRM
    path('todo_add/', v.todo_create, name="todo_add"),
    path('todo_update/<int:pk>/', v.todo_update, name="todo_update"),
    path('todo_delete/<int:pk>/', v.todo_delete, name="todo_delete"),
    path('todo_markcomplete/<int:pk>/', v.todo_markcomplete, name="todo_markcomplete"),
    path('todo_completed/', v.completed_todos, name="completed_todos"),
    path('todo_markincomplete/<int:pk>/', v.todo_markincomplete, name="todo_markincomplete"),
    path('signup/', v.signup_view, name="signup")
    #path('', views.todo_create, name="todo_create"),
]

