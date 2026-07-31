from django.urls import path
from .views import *
from .auth import *
urlpatterns = [
  path('register/', RegisterView.as_view(), name='register'),
  path('login/', LoginView.as_view(), name='login'),
  path("brand/", BrandAPIView.as_view(), name="brand"),
  path("brand/<int:pk>/", BrandAPIView.as_view(), name="brand"),
  path("category/", CategoryAPIView.as_view(), name="category"),
  path("product/", ProductCreateView.as_view(), name="product"),
  path('products/<int:product_id>/images/', ProductImageUploadView.as_view()),
  

]