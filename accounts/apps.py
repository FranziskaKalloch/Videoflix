'''Configure the account management application.'''

from django.apps import AppConfig


class AccountsConfig(AppConfig):
    '''Configure the account application for Django.'''
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'accounts'
