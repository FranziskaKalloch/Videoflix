'''Define the email-based user model and its account manager.'''

from django.db import models
from django.contrib.auth.models import AbstractUser, BaseUserManager

class CustomUserManager(BaseUserManager):
    '''Create regular and administrative accounts using email addresses.'''
    def create_user(self, email, password=None, **extra_fields):
        '''Create and save a user with a normalized email and hashed password.'''
        if not email:
            raise ValueError("Die E-Mail Adresse muss angegeben werden")
        email = self.normalize_email(email)
        extra_fields.setdefault("username", email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user
    
    def create_superuser(self, email, password=None, **extra_fields):
        '''Create a superuser after validating administrative account flags.'''
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)
        
        staff = extra_fields["is_staff"]
        if staff is not True:
            raise ValueError("Du hast keine Berechtigung")
        
        superuser = extra_fields["is_superuser"]
        if superuser is not True:
            raise ValueError("Du hast keine Berechtigung")
        
        return self.create_user(email, password, **extra_fields)

class User(AbstractUser):
    '''Store email-based accounts that require activation before login.'''
    email = models.EmailField(unique=True)
    is_active = models.BooleanField(default=False)
    username = models.CharField(max_length=254, unique=True)
    
    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []
    
    def __str__(self):
        '''Return the email address identifying this user.'''
        return self.email
    
    objects = CustomUserManager() 