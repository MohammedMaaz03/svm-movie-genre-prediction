# C:\Users\Maaz_PC\Desktop\ML sample\GUI\GUI\urls.py

from django.contrib import admin
from django.urls import path
from basics.views import predict, LogoutPage, SignupPage, LoginPage, export_pdf

urlpatterns = [
    path('admin/', admin.site.urls),
    # Change '' to 'login/' so the URL http://127.0.0.1:8000/login/ works
    path('login/', LoginPage, name='login'), 
    path('', LoginPage), # Optional: This keeps the empty root working too
    path('signup/', SignupPage, name='signup'),
    path('logout/', LogoutPage, name='logout'),
    path('predict/', predict, name='predict'),
    path('export_pdf/', export_pdf, name='export_pdf'),
]