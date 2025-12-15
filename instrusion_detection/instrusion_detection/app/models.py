from django.db import models
from django.contrib.auth.models import User
from django.contrib.auth.hashers import make_password, check_password

class UploadedFile(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)  # File uploader
    file = models.FileField(upload_to="uploads/")
    file_name = models.CharField(max_length=255)
    security_question = models.CharField(max_length=255, default="")  # Security question
    security_answer = models.CharField(max_length=255, default="")  # Security answer
    password = models.CharField(max_length=255)  
    uploader_mail = models.EmailField(max_length=255)


class UserInfo(models.Model):
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=255)  # Store hashed password
    security_ques = models.CharField(max_length=255)
    answer = models.CharField(max_length=255)

    def save(self, *args, **kwargs):
        # Hash the password if it's not already hashed
        if not self.password.startswith('pbkdf2_sha256$'):
            self.password = make_password(self.password)
        super(UserInfo, self).save(*args, **kwargs)

    def check_password(self, raw_password):
        return check_password(raw_password, self.password)

    def __str__(self):
        return self.email

from django.db import models

class File(models.Model):
    file_name = models.CharField(max_length=255)
    file = models.FileField(upload_to='uploads/')
    uploader_mail = models.EmailField(max_length=255)
    # Add other fields as necessary

    def __str__(self):
        return self.file_name

