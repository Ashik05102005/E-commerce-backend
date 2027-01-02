from rest_framework.generics import CreateAPIView
from rest_framework.permissions import AllowAny
from .serializers import UserSerializer, CustomTokenObtainPairSerializer , LogoutSerializer
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework.generics import GenericAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from rest_framework.generics import GenericAPIView 
from rest_framework.mixins import( ListModelMixin , CreateModelMixin ,
                                  UpdateModelMixin , RetrieveModelMixin , DestroyModelMixin)
from .serializers import AddressSerializer , CurrentUserSerializer
from .models import Address
from rest_framework.views import APIView



# Create your views here.
class RegisterAPIView(CreateAPIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    serializer_class = UserSerializer

class CustomTokenObtainPairView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer

class LogoutAPIView(GenericAPIView):
    serializer_class = LogoutSerializer
    permission_classes = [IsAuthenticated]

    def post(self , request , *args , **kwargs):
        serilaizer = self.get_serializer(data = request.data)
        serilaizer.is_valid(raise_exception = True)
        serilaizer.save()

        return Response(
            {'message' : 'Successfully logged out' },
            status = status.HTTP_205_RESET_CONTENT
        )

class AddressListCreateAPI(GenericAPIView , ListModelMixin ,CreateModelMixin):
    serializer_class = AddressSerializer
    permission_classes = [IsAuthenticated]
    
    def get(self, request, *args, **kwargs):
        return self.list(request, *args, **kwargs)
    def post(self, request, *args, **kwargs):
        return self.create(request, *args, **kwargs)

    def get_queryset(self):
        return Address.objects.filter(user = self.request.user )

class AddressDetailAPI(GenericAPIView , UpdateModelMixin , RetrieveModelMixin , DestroyModelMixin):
    serializer_class = AddressSerializer
    permission_classes = [IsAuthenticated]

    def get(self, request, *args, **kwargs):
        return self.retrieve(request, *args, **kwargs)
    
    def put(self, request, *args, **kwargs):
        return self.update(request, *args, **kwargs)
    
    def patch(self, request, *args, **kwargs):
        return self.partial_update(request, *args, **kwargs)
    
    def delete(self, request, *args, **kwargs):
        return self.destroy(request, *args, **kwargs)

    def get_queryset(self):
        return Address.objects.filter(
            user = self.request.user
        )

class CurrentUserAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self , request) : 
        serializer = CurrentUserSerializer(request.user)
        
        return Response(serializer.data)