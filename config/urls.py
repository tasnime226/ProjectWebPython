"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import include, path
from django.urls import path, include
from django.contrib.auth.views import LoginView, LogoutView
from Entreprise_App.views import inscriptionView

from rest_framework.authtoken.views import obtain_auth_token
from rest_framework_simplejwt.views import TokenRefreshView, TokenVerifyView, TokenObtainPairView


from rest_framework.routers import DefaultRouter
from Exception_App.api_views import ExceptionViewSet
from rest_framework import routers
from rest_framework.authtoken.views import obtain_auth_token

router = DefaultRouter()
router.register('expeditions', ExceptionViewSet)

#GET /api/expeditions/
#POST /api/expeditions/
#PUT /api/expeditions/<id>/
#DELETE /api/expeditions/<id>/




urlpatterns = [
    path('admin/', admin.site.urls),
    path('expeditions/', include('Exception_App.urls')),
     path('vehicules/', include('vehicule_App.urls')),
      path('offres/', include('offre_App.urls')),
      path('entreprises/', include('Entreprise_App.urls')),
      path(
        'Login/',
        LoginView.as_view(template_name='login.html'),
        name='Login'
    ),

    path(
        'Logout/',
        LogoutView.as_view(next_page='Login'),
        name='Logout'
    ),

    path('inscription/', inscriptionView, name='Inscription'),

    path('api/', include(router.urls)),
    path('api-auth/', include('rest_framework.urls')),  
    #path('api/auth/token/', obtain_auth_token),
    path('api/auth/token/refresh/',TokenRefreshView.as_view(), name='token_refresh'),
    path('api/auth/token/verify/', TokenVerifyView.as_view(), name='token_verify'),
    path('api/token/',TokenObtainPairView.as_view(), name='token_obtain_pair'),

   
]