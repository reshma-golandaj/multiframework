from django.conf import settings
from django.db import models
class Company(models.Model):
    name=models.CharField(max_length=160); slug=models.SlugField(unique=True)
    def __str__(self): return self.name
class User(models.Model):
    auth_user=models.OneToOneField(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='esg_profile'); company=models.ForeignKey(Company,on_delete=models.CASCADE); role=models.CharField(max_length=40,default='reporter')
class Framework(models.Model):
    code=models.CharField(max_length=20,unique=True); name=models.CharField(max_length=100); color=models.CharField(max_length=10,default='#1976d2')
    def __str__(self): return self.code
class CanonicalDatapoint(models.Model):
    TYPES=[('text','Text'),('number','Number'),('decimal','Decimal'),('yes_no','Yes/No'),('dropdown','Dropdown'),('file','File Upload')]
    code=models.CharField(max_length=20,unique=True); name=models.CharField(max_length=200); question_text=models.TextField(); answer_type=models.CharField(max_length=20,choices=TYPES); unit=models.CharField(max_length=30,blank=True); options=models.JSONField(default=list,blank=True)
class FrameworkDatapoint(models.Model):
    framework=models.ForeignKey(Framework,on_delete=models.CASCADE,related_name='datapoints'); reference=models.CharField(max_length=100); name=models.CharField(max_length=200)
    class Meta: unique_together=('framework','reference')
class DatapointMapping(models.Model):
    framework_datapoint=models.OneToOneField(FrameworkDatapoint,on_delete=models.CASCADE,related_name='mapping'); canonical_datapoint=models.ForeignKey(CanonicalDatapoint,on_delete=models.CASCADE,related_name='mappings')
class Question(models.Model):
    canonical_datapoint=models.ForeignKey(CanonicalDatapoint,on_delete=models.CASCADE); text_override=models.TextField(blank=True)
class Report(models.Model):
    company=models.ForeignKey(Company,on_delete=models.CASCADE,related_name='reports'); reporting_year=models.CharField(max_length=20); frameworks=models.ManyToManyField(Framework); status=models.CharField(max_length=20,default='draft'); created_at=models.DateTimeField(auto_now_add=True)
class Answer(models.Model):
    report=models.ForeignKey(Report,on_delete=models.CASCADE,related_name='answers'); canonical_datapoint=models.ForeignKey(CanonicalDatapoint,on_delete=models.CASCADE); value=models.TextField(blank=True); uploaded_file=models.FileField(upload_to='answers/',blank=True,null=True); updated_at=models.DateTimeField(auto_now=True)
    class Meta: unique_together=('report','canonical_datapoint')