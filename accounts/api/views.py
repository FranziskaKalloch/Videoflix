'''Handle registration, activation, authentication, and password resets.'''

from django.contrib.auth.tokens import default_token_generator, PasswordResetTokenGenerator
from django.utils.http import urlsafe_base64_decode

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError, InvalidToken
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.views import TokenRefreshView

from .serializers import RegisterSerializer, LoginSerializer, PasswordResetSerializer, PasswordConfirmSerializer
from ..models import User
from .utils import send_activation_mail, send_password_reset_mail
import os

class RegisterView(APIView):
    '''Register new accounts and send account activation emails.'''
    permission_classes = [AllowAny]
    
    def post(self, request):
        ''' Register an inactive user, send an activation email, and return the registration details. '''
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        activation_token = default_token_generator.make_token(user)
        
        send_activation_mail(request, user, activation_token)
        
        return Response({
            "user": {
                "id": user.id,
                "email": user.email,
            },
            "token": "activation_token"
            }, status=status.HTTP_201_CREATED) 

class ActivationView(APIView):
    '''Activate user accounts using an encoded ID and activation token.'''
    permission_classes = [AllowAny]
    
    def get(self, request, uidb64, token):
        ''' Decode the user ID, validate the activation token, and activate the account. '''
        try:
            uid = urlsafe_base64_decode(uidb64).decode()
            user = User.objects.get(pk=uid)
        except (ValueError, TypeError, UnicodeDecodeError, User.DoesNotExist):
            return Response(
                {"error": "Ungültiger Aktivierungslink."
                    },
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if not default_token_generator.check_token(user, token):
            return Response(
                {"error": "Ungültiger oder abgelaufener Token"}, status=status.HTTP_400_BAD_REQUEST
            )
        user.is_active = True
        user.save()

        return Response({
            "message": "Account successfully activated."
        }, status=status.HTTP_200_OK)
        

class LoginView(APIView):
    '''Authenticate users and issue JWT authentication cookies.'''
    permission_classes = [AllowAny]
    
    def post(self, request):
        ''' Authenticate the user, set JWT access and refresh tokens as HttpOnly cookies, and return the user details. '''
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        
        refresh_token = RefreshToken.for_user(user)
        access_token = str(refresh_token.access_token)
        
        response = Response({
                    "detail": "Login successful",
                    "user": {
                        "id": user.id,
                        "username": user.email
                    }
                }, status=status.HTTP_200_OK)
        
        response.set_cookie(
            key="access_token",
            value=access_token,
            httponly=True,
            secure=True,
            samesite="Lax",
            )
        response.set_cookie(
            key="refresh_token",
            value=str(refresh_token),
            httponly=True,
            secure=True,
            samesite="Lax",
            
        )
        
        return response
        
        
class LogoutView(APIView):
    '''Blacklist refresh tokens and remove authentication cookies.'''
    permission_classes = [AllowAny]
    
    def post(self, request):
        ''' Blacklist the refresh token, delete the authentication cookies, and return a logout confirmation. '''
        try:
            refresh_token = request.COOKIES.get("refresh_token")
            if not refresh_token:
                return Response({"error": "Refresh Token fehlt"}, status=status.HTTP_400_BAD_REQUEST)
            token = RefreshToken(refresh_token)     
            token.blacklist()
            
            response =  Response({
                "detail": "Logout successful! All tokens will be deleted. Refresh token is now invalid."
                }, status=status.HTTP_200_OK)
            
            response.delete_cookie("access_token")
            response.delete_cookie("refresh_token")
            
            return response
            
        except TokenError:
            return Response(status=status.HTTP_400_BAD_REQUEST)
        
class CustomTokenRefreshView(TokenRefreshView):
    
    '''Refresh access tokens using the refresh token cookie.'''
    def post(self, request, *args, **kwargs):
        ''' Validate the refresh token from the cookie, issue a new access token, and set it as an HttpOnly cookie. '''
        refresh_token = request.COOKIES.get("refresh_token")
        
        if not refresh_token:
            return Response({"error": "Refresh Token fehlt"}, status=status.HTTP_400_BAD_REQUEST)
        
        serializer = self.get_serializer(data = {
            "refresh": refresh_token
        })
        
        try:
            serializer.is_valid(raise_exception=True)
        except TokenError as error:
            raise InvalidToken(str(error))
        
        access_token = serializer.validated_data["access"]
        
        response = Response({
            "detail": "Token refreshed",
            "access": access_token
        }, status=status.HTTP_200_OK)
        
        response.set_cookie(
            key="access_token", 
            value=access_token,  
            httponly=True, 
            secure=True,  
            samesite="Lax", 
        )
        
        return response
    
class PasswordResetView(APIView):
    '''Send password reset emails for registered email addresses.'''
    permission_classes = [AllowAny]
    
    def post(self, request):
        ''' Validate the email address, generate a password reset token, and send a password reset email. '''
        serializer = PasswordResetSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        email = serializer.validated_data['email']
        user = User.objects.get(email=email)
        
        reset_token = default_token_generator.make_token(user)
        
        send_password_reset_mail(request, user, reset_token)
        
        return Response({
            "detail": "An email has been sent to reset your password."
        }, status=status.HTTP_200_OK)
    
class PasswordConfirmView(APIView):
    '''Validate reset links and update user passwords.'''
    permission_classes = [AllowAny]
    
    def post(self, request, uidb64, token):
        ''' Validate the password reset link and new passwords, then save the user's new password. '''
        try:
            uid = urlsafe_base64_decode(uidb64).decode() 
            user = User.objects.get(pk=uid)
        except (ValueError, TypeError, UnicodeDecodeError, User.DoesNotExist):
            return Response(
                {"error": "Ungültiger Passwort-Reset-Link."
                }, 
                status=status.HTTP_400_BAD_REQUEST
                )
        token_is_valid = default_token_generator.check_token(user, token)
        
        if not token_is_valid:
            return Response({"error": "Ungültiger oder abgelaufener Reset-Token.“"}, status=status.HTTP_400_BAD_REQUEST)
        
        serializer = PasswordConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        new_password = serializer.validated_data["new_password"]
        user.set_password(new_password)
        user.save()
        
        return Response({
            "detail": "Your Password has been successfully reset."
        })
        
        