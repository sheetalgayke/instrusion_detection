from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.shortcuts import render, redirect
from .models import UploadedFile,UserInfo
# from .forms import UploadFileForm
from django.contrib.auth.decorators import login_required
from django.contrib.auth.hashers import make_password
from django.shortcuts import render, get_object_or_404
from .models import File, UserInfo
from .forms import SecurityVerificationForm
from django.contrib import messages
from django.shortcuts import render, get_object_or_404
from django.http import FileResponse, HttpResponseForbidden
from django.contrib.auth.hashers import check_password
from .models import UploadedFile, UserInfo
from .forms import SecurityVerificationForm
from django.shortcuts import render, get_object_or_404
from django.contrib import messages
from .models import File, UserInfo
from .forms import SecurityVerificationForm


def index(request):
    return render(request, 'index.html')

def register(request):
    if request.method == "POST":
        fname = request.POST.get("fname")
        lname = request.POST.get("lname")
        email = request.POST.get("username")
        password = request.POST.get("password")
        cpassword = request.POST.get("cpassword")
        security_ques = request.POST.get("security_question")
        answer = request.POST.get("security_answer")

        # Password Confirmation Check
        if password != cpassword:
            messages.error(request, "Passwords do not match!")
            return redirect("register")

        # Check if user already exists
        if User.objects.filter(username=email).exists():
            messages.error(request, "Email already registered!")
            return redirect("register")

        # Create User in Django's User Model
        user = User.objects.create_user(username=email, email=email, password=password, first_name=fname, last_name=lname)
        user.save()

        # Store Data in Custom UserInfo Model (Without cpassword)
        user_info = UserInfo(
            first_name=fname,
            last_name=lname,
            email=email,
            password=make_password(password),  # Hash the password
            security_ques=security_ques,
            answer=answer
        )
        user_info.save()

        messages.success(request, "Registration Successful! You can now log in.")
        return redirect("log_in")

    return render(request, "register.html")


def log_in(request):
    # If the user is already logged in, redirect to dashboard
    if request.user.is_authenticated:
        return redirect("userdashboard")
    
    if request.method == "POST":
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(username=username, password=password)
        
        if user is not None:
            login(request, user)  # Log the user in
            messages.success(request, "Log In Successful!")  # Show success message
            return redirect("userdashboard")  # Redirect to user dashboard after successful login
        else:
            messages.error(request, "Invalid Username or Password.")  # Show error message
            return redirect("log_in")  # Stay on the login page in case of failure
    
    return render(request, "log_in.html", {'action': 'log_in'})

def dashboard(request):
    
    return render(request, 'dashboard.html')

def userdashboard(request):
    first_name = request.user.first_name  # Get the logged-in user's first name
    files = UploadedFile.objects.all()
    uploader_mail = UploadedFile.uploader_mail
    return render(request, "userdashboard.html", {"first_name": first_name, 'files': files})
  

def reports(request):
    return render(request, 'reports.html')  

def users(request):
    return render(request, 'users.html')  

def settings(request):
    return render(request, 'settings.html') 

def logout_view(request):
    logout(request)
    messages.success(request, "You have been logged out.")
    return redirect('log_in')


def upload_file(request):
    if request.method == 'POST' and request.FILES:
        file_name = request.POST['file_name']  # Get the file name from POST data
        uploaded_file = request.FILES['file_name1']  # Get the uploaded file from the request
        uploaded_mail = request.user.email

        # Save the file to the database with the logged-in user
        new_file = UploadedFile(user=request.user, file_name=file_name, file=uploaded_file, uploader_mail=uploaded_mail)
        new_file.save()

        messages.success(request, "File uploaded successfully!")  # Display success message
        return redirect('upload_file')  # Redirect to the upload page after saving

    # Retrieve all uploaded files to display them
    files = UploadedFile.objects.all()
    return render(request, 'userdashboard.html', {'files': files})
def uploaded_files(request):
    files = UploadedFile.objects.all()
    return render(request, 'uploaded_files.html', {'files': files})


def update_first_name(request):
    if request.method == "POST":
        new_first_name = request.POST.get("first_name")  # Get the new first name from form input
        if request.user.is_authenticated:
            user = request.user
            user.first_name = new_first_name
            user.save()  # Save the updated name in the database
            messages.success(request, "First name updated successfully!")
            return redirect("userdashboard")
    return render(request, "update_profile.html")


from django.core.mail import send_mail


def download_file(request, file_id):
    file_obj = get_object_or_404(UploadedFile, id=file_id)
    uploader_info = get_object_or_404(UserInfo, email=file_obj.user.email)  # Get uploader's info

    if request.method == "POST":
        form = SecurityVerificationForm(request.POST)
        if form.is_valid():
            security_answer = form.cleaned_data["security_answer"]
            password = form.cleaned_data["password"]

            # Verify the uploader's security answer and password
            if uploader_info.answer.lower() == security_answer.lower() and check_password(password, uploader_info.password):
                return FileResponse(file_obj.file, as_attachment=True)  # Allow file download
            else:
                # Notify uploader of failed attempt
                attempt_user_name = request.user.first_name if request.user.is_authenticated else "Unknown User"
                attempt_user_lname = request.user.last_name if request.user.is_authenticated else "Unknown User"
                attempted_user_email = request.user.email if request.user.is_authenticated else "Unknown User"
                send_email_to_uploader(file_obj.user.email, file_obj.file_name, attempted_user_email, attempt_user_name, attempt_user_lname)
                return HttpResponseForbidden("Incorrect security answer or password. Download denied.")

    else:
        form = SecurityVerificationForm()

    return render(request, "verify_download.html", {
        "form": form,
        "file": file_obj
    })

def send_email_to_uploader(uploader_email, file_name, attempted_user_email, attempt_user_name, attempt_user_lname):
    subject = "Unauthorized Download Attempt Detected"
    message = f"Someone {attempt_user_name} {attempt_user_lname} (Email: {attempted_user_email}) attempted to download your file '{file_name}' but failed security verification.\n\nIf this was not you, please take appropriate action."

    try:
        send_mail(
            subject,
            message,
            'projectpanel9@gmail.com',  # Sender email
            [uploader_email],  # Only send email to the uploader
            fail_silently=False,
        )
        print("Email notification sent successfully to the uploader.")
    except Exception as e:
        print(f"Error sending email: {e}")



    
from django.shortcuts import render, redirect
from django.contrib import messages
import pandas as pd
import joblib

# Load model and label encoders once
model = joblib.load("intrusion_detection_model.pkl")
label_encoders = joblib.load("label_encoders.pkl")

def prediction_submit(request):
    if request.method == 'POST':
        # Step 1: Capture input data
        input_data = {
            'duration': int(request.POST.get('duration')),
            'protocol': request.POST.get('protocol'),
            'source_ip': request.POST.get('source_ip'),
            'destination_ip': request.POST.get('destination_ip'),
            'source_port': int(request.POST.get('source_port')),
            'destination_port': int(request.POST.get('destination_port')),
            'bytes_sent': int(request.POST.get('bytes_sent')),
            'bytes_received': int(request.POST.get('bytes_received')),
            'packet_count': int(request.POST.get('packet_count')),
            'flags': request.POST.get('flags'),
            'attempted_logins': int(request.POST.get('attempted_logins')),
            'failed_logins': int(request.POST.get('failed_logins')),
            'malicious_activity_score': float(request.POST.get('malicious_activity_score')),
        }

        # Step 2: Apply label encoding for required fields
        for col in input_data:
            if col in label_encoders:
                input_data[col] = label_encoders[col].transform([input_data[col]])[0]

        # Step 3: Predict using model
        input_df = pd.DataFrame([input_data])
        prediction = model.predict(input_df)[0]  # 0 = Normal, 1 = Intrusion

        result_msg = "Intrusion Detected" if prediction == 1 else "No Intrusion Detected"
        messages.success(request, f'Prediction Result: {result_msg}')

        # Step 4: Redirect to a page that shows success modal
        return redirect('userdashboard')  # Replace with your real template URL name

    return redirect('userdashboard')
