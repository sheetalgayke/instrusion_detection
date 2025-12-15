from django.contrib import admin

from app.models import UploadedFile,UserInfo

# Register your models here.
admin.site.register(UploadedFile)
admin.site.register(UserInfo)

