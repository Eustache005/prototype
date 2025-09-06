"""
URL configuration for shop project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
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
from django.urls import path
from store.views import *
from accounts.views import *
from django.conf.urls.static import static
from shop import settings

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', index, name="index"),
    path('search', product_search, name="search-product"),
    path('send', send_to_email, name="send_email"),
    path('cart', cart, name="cart"),
    path('mapping', mapping, name="mapping"),
    path('add', add_to_cart, name="add-to-cart"),
    path('update/<int:order_id>/', update_cart, name="update-cart"),
    path('remove/<int:order_id>/', remove_from_cart, name="remove-from-cart"),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
