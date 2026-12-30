from rest_framework.generics import CreateAPIView
from rest_framework.permissions import AllowAny
from .serializers import UserSerializer, CustomTokenObtainPairSerializer , LogoutSerializer
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework.generics import GenericAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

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