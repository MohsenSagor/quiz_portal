import random
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404, redirect, render

from .forms import LoginForm, ParticipantForm, RegistrationForm
from .models import Option, Participant, Quiz, QuizResult


def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        user_form = RegistrationForm(request.POST)
        participant_form = ParticipantForm(request.POST)
        if user_form.is_valid() and participant_form.is_valid():
            user = user_form.save()
            participant = participant_form.save(commit=False)
            participant.user = user
            participant.save()
            login(request, user)
            messages.success(request, 'Registration successful. Welcome to the quiz portal.')
            return redirect('dashboard')
    else:
        user_form = RegistrationForm()
        participant_form = ParticipantForm()

    return render(request, 'App_quiz/register.html', {
        'user_form': user_form,
        'participant_form': participant_form,
    })


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    form = LoginForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        username_or_email = form.cleaned_data['username_or_email']
        password = form.cleaned_data['password']
        username = username_or_email

        if '@' in username_or_email:
            user = User.objects.filter(email__iexact=username_or_email).first()
            if user:
                username = user.username

        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('dashboard')
        messages.error(request, 'Invalid username/email or password.')

    return render(request, 'App_quiz/login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('login')


@login_required
def dashboard_view(request):
    participant = Participant.objects.filter(user=request.user).first()
    if not participant:
        if request.user.is_staff:
            return redirect('/admin/')
        messages.error(request, 'Please register as a participant before using the dashboard.')
        return redirect('register')

    quizzes = Quiz.objects.prefetch_related('questions').all()
    latest_results = (
        QuizResult.objects
        .filter(participant=participant)
        .select_related('quiz')
        .order_by('-submitted_at')[:10]
    )
    return render(request, 'App_quiz/dashboard.html', {
        'participant': participant,
        'quizzes': quizzes,
        'latest_results': latest_results,
    })


@login_required
def take_quiz_view(request, quiz_id):
    participant = get_object_or_404(Participant, user=request.user)
    quiz = get_object_or_404(Quiz.objects.prefetch_related('questions__options'), pk=quiz_id)
    questions = list(quiz.questions.all())

    if request.method == 'POST':
        total_questions = len(questions)
        score = 0
        for question in questions:
            selected_option_id = request.POST.get(f'question_{question.id}')
            if selected_option_id and Option.objects.filter(
                id=selected_option_id,
                question=question,
                is_correct=True,
            ).exists():
                score += 1

        result = QuizResult.objects.create(
            participant=participant,
            quiz=quiz,
            score=score,
            total_questions=total_questions,
        )
        return redirect('result', result_id=result.id)

    random.shuffle(questions)
    randomized_questions = []
    for question in questions:
        options = list(question.options.all())
        random.shuffle(options)
        randomized_questions.append({'question': question, 'options': options})

    return render(request, 'App_quiz/take_quiz.html', {
        'quiz': quiz,
        'randomized_questions': randomized_questions,
    })


@login_required
def result_view(request, result_id):
    participant = get_object_or_404(Participant, user=request.user)
    result = get_object_or_404(
        QuizResult.objects.select_related('quiz', 'participant'),
        pk=result_id,
        participant=participant,
    )
    better_results = QuizResult.objects.filter(
        quiz=result.quiz,
        score__gt=result.score,
    ).count()
    tied_earlier_results = QuizResult.objects.filter(
        quiz=result.quiz,
        score=result.score,
        submitted_at__lt=result.submitted_at,
    ).count()
    position = better_results + tied_earlier_results + 1

    return render(request, 'App_quiz/result.html', {
        'result': result,
        'position': position,
    })


@login_required
def leaderboard_view(request, quiz_id):
    quiz = get_object_or_404(Quiz, pk=quiz_id)
    results = QuizResult.objects.filter(quiz=quiz).select_related('participant')
    ranked_results = [
        {'position': index + 1, 'result': result}
        for index, result in enumerate(results)
    ]
    return render(request, 'App_quiz/leaderboard.html', {
        'quiz': quiz,
        'ranked_results': ranked_results,
    })
