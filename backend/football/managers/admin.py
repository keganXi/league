from django.contrib import admin

# models 
from managers.models import Manager, ManagerCareer, ManagerTacticsDraft

# Register your models here.

admin.site.register(Manager)
admin.site.register(ManagerCareer)
admin.site.register(ManagerTacticsDraft)
