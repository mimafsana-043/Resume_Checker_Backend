from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework import status

from .models import Resume
from .services.parser import parse_pdf, parse_docx
from .services.ai_checker import ai_check_resume
from .services.job_matcher import match_resume_with_job
from .services.suggestion_engine import generate_resume_suggestions


class UploadResumeView(APIView):
    authentication_classes = []
    permission_classes = []
    parser_classes = [MultiPartParser, FormParser]

    def get(self, request):
        return Response({
            "detail": "Upload a resume with POST multipart/form-data to this endpoint.",
            "accepted_fields": ["file", "resume", "resume_file"],
            "accepted_types": ["PDF", "DOCX"],
        })

    def post(self, request):
        uploaded_file = request.FILES.get("file") or request.FILES.get("resume")
        job_description = request.data.get("job_description", "").strip()

        if uploaded_file is None and request.FILES:
            uploaded_file = next(iter(request.FILES.values()))

        if not uploaded_file:
            return Response(
                {
                    "error": "No file uploaded",
                    "hint": "Send multipart/form-data with a file field named 'file'.",
                    "received_file_keys": list(request.FILES.keys()),
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        file_name = uploaded_file.name.lower()

        if file_name.endswith(".pdf"):
            file_type = "pdf"
        elif file_name.endswith(".docx"):
            file_type = "docx"
        else:
            return Response(
                {"error": "Only PDF and DOCX files are allowed."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        resume = Resume.objects.create(file=uploaded_file)
        file_path = resume.file.path

        try:
            if file_type == "pdf":
                text = parse_pdf(file_path)
            else:
                text = parse_docx(file_path)
        except Exception:
            return Response(
                {
                    "error": "Could not read the uploaded file. Please upload a valid PDF or DOCX."
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        result = ai_check_resume(text)

        job_match_result = None
        if job_description:
            job_match_result = match_resume_with_job(text, job_description)

        smart_suggestions = generate_resume_suggestions(
            text,
            result["section_scores"],
            job_match_result
        )

        resume.extracted_text = text
        resume.score = result["total_score"]
        resume.suggestions = result["suggestions"]
        resume.save()

        return Response({
            "id": resume.id,
            "file_url": resume.file.url,
            "total_score": result["total_score"],
            "section_scores": result["section_scores"],
            "suggestions": result["suggestions"],
            "smart_suggestions": smart_suggestions,
            "job_match": job_match_result,
            "text_preview": text[:300],
        })