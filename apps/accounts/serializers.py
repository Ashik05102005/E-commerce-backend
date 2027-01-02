from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from .models import Address
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.tokens import RefreshToken



User = get_user_model()

class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        write_only = True , 
        validators = [validate_password]
    )

    class Meta :
        model = User
        fields = ['id','email','first_name','last_name','password','date_joined']
        extra_kwargs = {
            'id' : {'read_only':True},
            'date_joined' : {'read_only':True},
        }

    def create(self, validated_data):
        password = validated_data.pop('password')
        user = User.objects.create_user(password=password,**validated_data)
        return user

class AddressSerializer(serializers.ModelSerializer):
    user = serializers.HiddenField(
        default = serializers.CurrentUserDefault()
    )

    class Meta :
        model = Address
        fields = '__all__'
        extra_kwargs = {
            'id' : {'read_only':True},
            'created_at' : {'read_only':True},
        }

class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    def validate(self, attrs):
        data = super().validate(attrs)
        data['user'] = {
            'id': self.user.id,
            'email': self.user.email,
            'first_name': self.user.first_name,
            'last_name': self.user.last_name,
        }
        return data

class LogoutSerializer(serializers.Serializer):
    refresh = serializers.CharField()

    def validate(self, attrs):
        try:
            self.token = RefreshToken(attrs['refresh'])
        except Exception:
            raise serializers.ValidationError(
                {'refresh': 'Invalid or expired refresh token.'}
            )
        return attrs
    
    def save(self, **kwargs):
        self.token.blacklist()

class CurrentUserSerializer(serializers.ModelSerializer):

    groups = serializers.SlugRelatedField(
        many=True,
        read_only=True,
        slug_field='name'
    )

    class Meta:
        model = User
        fields = [
            'id',
            'email',
            'first_name',
            'last_name',
            'groups',
        ]
        