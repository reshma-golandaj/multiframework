from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from functools import wraps
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from .models import Answer, CanonicalDatapoint, Framework, Report, User as ESGUser
import json


def body(request):
    try:
        return json.loads(request.body or '{}')
    except json.JSONDecodeError:
        return {}


def current_company(request):
    return request.user.esg_profile.company


def esg_profile_required(view_func):
    """Require the company profile used to scope ESG reports."""
    @wraps(view_func)
    def wrapped(request, *args, **kwargs):
        if not hasattr(request.user, 'esg_profile'):
            logout(request)
            messages.error(request, 'Your account is not linked to an ESG company profile.')
            return redirect('login')
        return view_func(request, *args, **kwargs)
    return wrapped


def report_payload(report):
    selected = report.frameworks.all()
    framework_ids = selected.values_list('id', flat=True)
    datapoints = (CanonicalDatapoint.objects.filter(
        mappings__framework_datapoint__framework_id__in=framework_ids
    ).distinct().prefetch_related('mappings__framework_datapoint__framework'))
    answers = {answer.canonical_datapoint_id: answer for answer in report.answers.all()}
    questions = []
    for datapoint in datapoints:
        references = []
        for mapping in datapoint.mappings.all():
            framework_datapoint = mapping.framework_datapoint
            if framework_datapoint.framework_id in framework_ids:
                references.append({
                    'framework': framework_datapoint.framework.code,
                    'reference': framework_datapoint.reference,
                    'color': framework_datapoint.framework.color,
                })
        questions.append({
            'id': datapoint.id, 'code': datapoint.code, 'name': datapoint.name,
            'text': datapoint.question_text, 'answer_type': datapoint.answer_type,
            'unit': datapoint.unit, 'options': datapoint.options,
            'frameworks': references,
            'answer': answers[datapoint.id].value if datapoint.id in answers else '',
        })
    return {
        'id': report.id, 'reporting_year': report.reporting_year, 'status': report.status,
        'frameworks': [{'id': framework.id, 'code': framework.code, 'name': framework.name,
                        'color': framework.color} for framework in selected],
        'questions': questions,
    }


# Template pages

def login_page(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'login.html')


@login_required
@esg_profile_required
def dashboard_page(request):
    return render(request, 'dashboard.html', {'company': current_company(request)})


@login_required
@esg_profile_required
def create_report_page(request):
    return render(request, 'create_report.html', {'company': current_company(request)})


@login_required
@esg_profile_required
def questionnaire_page(request, report_id):
    report = get_object_or_404(Report, id=report_id, company=current_company(request))
    return render(request, 'questionnaire.html', {'report': report, 'company': current_company(request)})


@login_required
@esg_profile_required
def report_summary_page(request, report_id):
    report = get_object_or_404(Report, id=report_id, company=current_company(request))
    return render(request, 'report_summary.html', {'report': report, 'company': current_company(request)})


@api_view(['POST'])
@permission_classes([AllowAny])
def login_view(request):
    data = body(request)
    user = authenticate(request, username=data.get('username'), password=data.get('password'))
    if not user:
        return Response({'detail': 'Invalid credentials'}, status=400)
    try:
        profile = user.esg_profile
    except ESGUser.DoesNotExist:
        return Response({
            'detail': 'This account is not linked to an ESG company profile. Contact an administrator.'
        }, status=403)
    login(request, user)
    return Response({'username': user.username, 'company': profile.company.name})


@api_view(['POST'])
def logout_view(request):
    logout(request)
    return Response(status=204)


@api_view(['GET'])
def me(request):
    return Response({'username': request.user.username, 'company': current_company(request).name})


@api_view(['GET'])
def frameworks(request):
    return Response([{'id': f.id, 'code': f.code, 'name': f.name, 'color': f.color} for f in Framework.objects.all()])


@api_view(['GET', 'POST'])
def reports(request):
    company = current_company(request)
    if request.method == 'GET':
        return Response([{'id': r.id, 'reporting_year': r.reporting_year, 'status': r.status,
                          'frameworks': [f.code for f in r.frameworks.all()]}
                         for r in company.reports.all().order_by('-created_at')])
    data = body(request)
    selected = Framework.objects.filter(id__in=data.get('framework_ids', []))
    if not selected.exists():
        return Response({'detail': 'Select at least one framework'}, status=400)
    report = Report.objects.create(company=company, reporting_year=data.get('reporting_year', 'FY 2025-26'))
    report.frameworks.set(selected)
    return Response(report_payload(report), status=201)


@api_view(['GET'])
def report_detail(request, report_id):
    report = get_object_or_404(Report, id=report_id, company=current_company(request))
    return Response(report_payload(report))


@api_view(['PUT'])
def save_answers(request, report_id):
    report = get_object_or_404(Report, id=report_id, company=current_company(request))
    if report.status == 'submitted':
        return Response({'detail': 'Submitted reports cannot be changed.'}, status=400)
    valid_ids = set(CanonicalDatapoint.objects.filter(
        mappings__framework_datapoint__framework__in=report.frameworks.all()
    ).values_list('id', flat=True).distinct())
    for item in body(request).get('answers', []):
        try:
            datapoint_id = int(item.get('canonical_datapoint_id'))
        except (TypeError, ValueError):
            return Response({'detail': 'An answer has an invalid datapoint ID.'}, status=400)
        if datapoint_id not in valid_ids:
            return Response({'detail': 'An answer does not belong to this report.'}, status=400)
        Answer.objects.update_or_create(
            report=report, canonical_datapoint_id=datapoint_id,
            defaults={'value': str(item.get('value', ''))},
        )
    return Response(report_payload(report))


@api_view(['POST'])
def submit_report(request, report_id):
    report = get_object_or_404(Report, id=report_id, company=current_company(request))
    if report.status == 'submitted':
        return Response({'detail': 'This report has already been submitted.'}, status=400)
    report.status = 'submitted'
    report.save(update_fields=['status'])
    return Response(report_payload(report))
