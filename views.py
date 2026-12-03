from django.shortcuts import render, get_object_or_404, redirect
from .models import Course, Lesson, Question, Choice, Enrollment, Submission


def submit(request, course_id):
    course = get_object_or_404(Course, pk=course_id)
    user = request.user
    enrollment, _ = Enrollment.objects.get_or_create(user=user, course=course)
    submission = Submission.objects.create(enrollment=enrollment)
    selected_ids = []
    for key in request.POST:
        if key.startswith('choice'):
            choice_id = int(request.POST[key])
            selected_ids.append(choice_id)
    submission.choices.set(selected_ids)
    submission.save()
    return redirect(
        'onlinecourse:show_exam_result',
        course_id=course.id,
        submission_id=submission.id,
    )


def show_exam_result(request, course_id, submission_id):
    course = get_object_or_404(Course, pk=course_id)
    submission = get_object_or_404(Submission, pk=submission_id)
    selected_ids = list(submission.choices.values_list('id', flat=True))
    total_score = 0
    max_score = 0
    for question in course.question_set.all():
        max_score += question.grade
        if question.is_get_score(selected_ids):
            total_score += question.grade
    grade = int((total_score / max_score) * 100) if max_score > 0 else 0
    context = {
        'course': course,
        'grade': grade,
        'selected_ids': selected_ids,
        'total_score': total_score,
        'max_score': max_score,
    }
    return render(request, 'onlinecourse/exam_result_bootstrap.html', context)
