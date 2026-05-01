from django.shortcuts import render

# Create your views here.
from rest_framework.views import APIView
from rest_framework.response import Response
from .models import Resume

class UploadResumeView(APIView):
    def post(self, request):
        file = request.FILES.get('file')
        resume = Resume.objects.create(file=file)
        return Response({"id": resume.id})