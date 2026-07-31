from django.shortcuts import render
from rest_framework.response import Response
from rest_framework import status
from rest_framework.views import APIView
from .models import *
from .serializer import *
from rest_framework.permissions import IsAuthenticated
from django.db import transaction
import json
from django.utils.text import slugify

 

# Create your views here.

class BrandAPIView(APIView):
  def get(self,request):
    print("brand")
    brand = Brand.objects.all()
    serialiazer = BrandSerializer(brand, many=True)
    return Response(serialiazer.data, status=200)
    
  def post(self, request):
        serializer = BrandSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(user=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
      
  def delete(self, request,pk=None):
    Brand.objects.get(pk=pk).delete()
    return Response({
      "message":"Brand deleted",
    },status=200)

class CategoryAPIView(APIView):

    def get(self, request):
        categories = Category.objects.all()
        serializer = CategorySerializer(categories, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = CategorySerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(user=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
      
      

# class ProductAPIView(APIView):
#     permission_classes = [IsAuthenticated]

#     @transaction.atomic
#     def post(self, request):
#         data = request.data.copy()

#         # 🔥 FIX: convert attributes BEFORE serializer validation
#         raw_attributes = data.get("attributes")
#         print(type(data.get("attributes")), data.get("attributes"))

#         if raw_attributes is None:
#             return Response(
#                 {"attributes": "This field is required."},
#                 status=400
#             )

#         if isinstance(raw_attributes, str):
#             try:
#                 data["attributes"] = json.loads(raw_attributes)
#             except json.JSONDecodeError:
#                 return Response(
#                     {"attributes": "Invalid JSON format"},
#                     status=400
#                 )

#         # 🔥 VALIDATION
#         serializer = ProductCreateSerializer(data=data)

#         if not serializer.is_valid():
#             return Response(serializer.errors, status=400)

#         product = serializer.save(created_by=request.user)

#         # 🔥 IMAGES (Cloudinary handles upload automatically)
#         images = request.FILES.getlist("images")

#         for image in images:
#             ProductImage.objects.create(product=product, image=image)

#         return Response(
#             {"message": "Product created successfully"},
#             status=201
#         )


def generate_unique_slug(name, instance_id=None):
    base_slug = slugify(name)
    slug = base_slug
    counter = 1

    while True:
        qs = Product.objects.filter(slug=slug)

        # 🔥 exclude current instance when updating
        if instance_id:
            qs = qs.exclude(id=instance_id)

        if not qs.exists():
            break

        slug = f"{base_slug}-{counter}"
        counter += 1

    return slug

class ProductCreateView(APIView):
    # def post(self, request):
    #     serializer = ProductCreateSerializer(
    #         data=request.data,
    #         context={'request': request}  # 🔥 needed for images
    #     )

    #     if serializer.is_valid():
    #         serializer.save(created_by=request.user)

    #         return Response({
    #             "message": "Product created successfully"
    #         }, status=status.HTTP_201_CREATED)

    #     print("ERROR:", serializer.errors)  # debug
    #     return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
   
   def get(self, request):
      products = Product.objects.all()
      serializer = ProductDetailSerializer(products, many=True)

      return Response(serializer.data, status=200)
   
   def post(self, request):
        data = request.data.copy()

        # 🔥 AUTO SLUG
        if not data.get("slug"):
            data["slug"] = generate_unique_slug(data.get("name"))

        serializer = ProductCreateSerializer(data=data)

        if serializer.is_valid():
            product = serializer.save(created_by=request.user)

            return Response({
                "message": "Product created successfully",
                "product_id": product.id,
                "slug": product.slug
            }, status=201)

        return Response(serializer.errors, status=400)
      

class ProductImageUploadView(APIView):
    
  def post(self, request, product_id):
    print("data id", product_id)
    try:
        product = Product.objects.get(id=product_id)
    except Product.DoesNotExist:
        return Response({"error": "Product not found"}, status=404)

    images = request.FILES.getlist('images')

    if not images:
        return Response({"error": "No images provided"}, status=400)

    for img in images:
        ProductImage.objects.create(product=product, image=img)

    return Response({
        "message": "Images uploaded successfully"
    }, status=201)