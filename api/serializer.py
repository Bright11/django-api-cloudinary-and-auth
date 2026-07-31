from rest_framework import serializers
from . models import *
from django.contrib.auth import authenticate
from django.contrib.auth import get_user_model
import json
from django.utils.text import slugify

User = get_user_model()

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password']

    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password']
        )
        return user




class LoginSerializer(serializers.Serializer):
  
    username_or_email = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        username_or_email = data.get('username_or_email')
        password = data.get('password')

        user = None

        # Try email first
        if '@' in username_or_email:
            try:
                user_obj = User.objects.get(email=username_or_email)
                user = authenticate(username=user_obj.username, password=password)
            except User.DoesNotExist:
                pass
        else:
            user = authenticate(username=username_or_email, password=password)

        if not user:
            raise serializers.ValidationError("Invalid credentials")

        data['user'] = user
        return data



class BrandSerializer(serializers.ModelSerializer):

    class Meta:
        model = Brand
        fields = ['id', 'name']



class CategorySerializer(serializers.ModelSerializer):
  parent_name = serializers.CharField(source='parent.name', read_only=True)
  class Meta:
    model = Category
    fields = ['id', 'name', 'parent','parent_name']        




# class ProductAttributeSerializer(serializers.ModelSerializer):
#   name = serializers.CharField(source='attribute', read_only=True)
#   class Meta:
#     model = ProductAttribute
#     fields = ['id', 'name', 'value']

class ProductAttributeSerializer(serializers.ModelSerializer):
    attribute_name = serializers.CharField(source='attribute.name')

    class Meta:
        model = ProductAttribute
        fields = ['attribute_name', 'value']
    
class ProductVariantSerializer(serializers.ModelSerializer):
  class Meta:
    model = ProductVariant
    fieldes = ['id','name', 'price','stock']
    

class ProductImageSerializer(serializers.ModelSerializer):
    image = serializers.SerializerMethodField()

    class Meta:
        model = ProductImage
        fields = ['id', 'image']

    def get_image(self, obj):
        if obj.image:
            return obj.image.url   # 🔥 full Cloudinary URL
        return None
        
        
class ProductSerializer(serializers.ModelSerializer):
    attributes = ProductAttributeSerializer(many=True, read_only=True)
    images = ProductImageSerializer(many=True, read_only=True)
    variants = ProductVariantSerializer(many=True, read_only=True)

    category = CategorySerializer(read_only=True)
    brand = BrandSerializer(read_only=True)

    class Meta:
        model = Product
        fields = [
            'id',
            'name',
            'slug',
            'description',
            'price',
            'stock',
            'category',
            'brand',
            'attributes',
            'images',
            'variants',
            'created_at',
        ]


class ProductAttributeWriteSerializer(serializers.Serializer):
    name = serializers.CharField()
    value = serializers.CharField()


# class ProductCreateSerializer(serializers.ModelSerializer):
#     attributes = ProductAttributeWriteSerializer(many=True)

#     class Meta:
#         model = Product
#         fields = [
#             'name', 'slug', 'description',
#             'price', 'stock', 'category',
#             'brand', 'attributes'
#         ]

#     def to_internal_value(self, data):
#         raw = data.get('attributes')

#         if raw is None:
#             raise serializers.ValidationError({
#                 "attributes": "This field is required."
#             })

#         data = data.copy()  # 🔥 important

#         # Handle QueryDict list from form-data
#         if isinstance(raw, list):
#             raw = raw[0]

#         # Convert JSON string → Python list
#         if isinstance(raw, str):
#             try:
#                 data['attributes'] = json.loads(raw)
#             except json.JSONDecodeError:
#                 raise serializers.ValidationError({
#                     "attributes": "Invalid JSON format"
#                 })

#         return super().to_internal_value(data)

#     def create(self, validated_data):
#         request = self.context.get('request')

#         attributes_data = validated_data.pop('attributes')

#         product = Product.objects.create(**validated_data)

#         # ✅ Save attributes
#         for attr in attributes_data:
#             attribute_obj, _ = Attribute.objects.get_or_create(
#                 name=attr['name']
#             )

#             ProductAttribute.objects.create(
#                 product=product,
#                 attribute=attribute_obj,
#                 value=attr['value']
#             )

#         # ✅ Save images (multiple)
#         if request and request.FILES:
#             images = request.FILES.getlist('images')
#             for img in images:
#                 ProductImage.objects.create(
#                     product=product,
#                     image=img
#                 )

#         return product



class ProductCreateSerializer(serializers.ModelSerializer):
    attributes = serializers.ListField(write_only=True)
    slug = serializers.CharField(required=False)  # optional

    class Meta:
        model = Product
        fields = [
            'name', 'slug', 'description',
            'price', 'stock', 'category',
            'brand', 'attributes'
        ]

    def create(self, validated_data):
        attributes_data = validated_data.pop('attributes')

        # 🔥 AUTO-GENERATE SLUG IF NOT PROVIDED
        if not validated_data.get('slug'):
            validated_data['slug'] = slugify(validated_data['name'])

        product = Product.objects.create(**validated_data)

        for attr in attributes_data:
            attribute_obj, _ = Attribute.objects.get_or_create(
                name=attr['name']
            )
            ProductAttribute.objects.create(
                product=product,
                attribute=attribute_obj,
                value=attr['value']
            )

        return product


# class FlexibleJSONListField(serializers.ListField):
#     def to_internal_value(self, data):
#         if isinstance(data, str):
#             try:
#                 data = json.loads(data)
#                 print("PARSED:", data, type(data[0]))  # 👈 add this
#             except json.JSONDecodeError:
#                 raise serializers.ValidationError("Invalid JSON format.")
#         return super().to_internal_value(data)


# class ProductAttributeWriteSerializer(serializers.Serializer):
#     name = serializers.CharField()
#     value = serializers.CharField()


# class ProductCreateSerializer(serializers.ModelSerializer):
#     attributes = FlexibleJSONListField(child=ProductAttributeWriteSerializer())

#     class Meta:
#         model = Product
#         fields = [
#             'name', 'slug', 'description', 'price',
#             'stock', 'category', 'brand', 'attributes'
#         ]

#     def create(self, validated_data):
#         attributes_data = validated_data.pop('attributes')
#         product = Product.objects.create(**validated_data)

#         for attr in attributes_data:
#             attribute_obj, _ = Attribute.objects.get_or_create(name=attr['name'])
#             ProductAttribute.objects.create(
#                 product=product,
#                 attribute=attribute_obj,
#                 value=attr['value']
#             )

#         return product



class ProductDetailSerializer(serializers.ModelSerializer):
    images = ProductImageSerializer(many=True, read_only=True)
    attributes = ProductAttributeSerializer(many=True, read_only=True)  # ✅ FIX HERE

    class Meta:
        model = Product
        fields = '__all__'