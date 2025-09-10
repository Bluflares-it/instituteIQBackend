from django.db import models
from django.utils import timezone
from django.contrib.auth.models import AbstractUser


from django.db import models
from django.contrib.auth.models import AbstractUser

# Base User
class CustomUser(AbstractUser):
    ROLE_CHOICES = (
        ("student", "Student"),
        ("teacher", "Teacher"),
        ("superadmin", "SuperAdmin"),
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)

    def __str__(self):
        return f"{self.username} ({self.role})"


# Teacher profile
class Teacher(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name="teacher_profile")
    phone_number = models.CharField(max_length=15, unique=True)
    specialization = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self):
        return f"{self.user.first_name} {self.user.last_name or ''}".strip()


# Student profile
class Student(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name="student_profile")
    batches = models.ManyToManyField('Batch', related_name="students", blank=True)

    def __str__(self):
        return f"{self.user.first_name} {self.user.last_name or ''}".strip()


# Superadmin profile (optional extra fields)
class Superadmin(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name="superadmin_profile")
    access_level = models.IntegerField(default=1)

    def __str__(self):
        return f"{self.user.username} (SuperAdmin)"




class Batch(models.Model):
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=255)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    teacher = models.ForeignKey('Teacher', on_delete=models.SET_NULL, null=True, related_name="batches")

    def __str__(self):
        return self.name



# Mock Tests
class MockTest(models.Model):
    mock_test_id = models.AutoField(primary_key=True)
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    date_conducted = models.DateField()
    batch = models.ForeignKey(Batch, on_delete=models.CASCADE, related_name="mock_tests")

    def __str__(self):
        return self.title
    
    class Meta:
        db_table = 'mocktest'


# Performance Tracking
class Performance(models.Model):
    performance_id = models.AutoField(primary_key=True)
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name="performances")
    mock_test = models.ForeignKey(MockTest, on_delete=models.CASCADE, related_name="performances")
    score = models.DecimalField(max_digits=5, decimal_places=2)
    total_marks = models.DecimalField(max_digits=5, decimal_places=2)

    def __str__(self):
        return f"{self.student} - {self.mock_test} : {self.score}"

    class Meta:
        db_table = 'performance'

# Actionable Insights
class Insight(models.Model):
    insight_id = models.AutoField(primary_key=True)
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name="insights")
    generated_on = models.DateTimeField(default=timezone.now)
    content = models.TextField()

    def __str__(self):
        return f"Insight for {self.student} on {self.generated_on}"
    
    class Meta:
        db_table = 'insight'
        


