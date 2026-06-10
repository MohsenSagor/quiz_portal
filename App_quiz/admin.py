from django.contrib import admin
from .models import Option, Participant, Question, Quiz, QuizResult


class OptionInline(admin.TabularInline):
    model = Option
    extra = 4


class QuestionInline(admin.TabularInline):
    model = Question
    extra = 1


@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    list_display = ('title', 'question_count')
    search_fields = ('title', 'description')
    inlines = [QuestionInline]

    def question_count(self, obj):
        return obj.questions.count()


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ('question', 'quiz')
    list_filter = ('quiz',)
    search_fields = ('question',)
    inlines = [OptionInline]


@admin.register(Option)
class OptionAdmin(admin.ModelAdmin):
    list_display = ('option', 'question', 'is_correct')
    list_filter = ('is_correct', 'question__quiz')
    search_fields = ('option',)


@admin.register(Participant)
class ParticipantAdmin(admin.ModelAdmin):
    list_display = ('name', 'student_class', 'age', 'gender', 'institution', 'user')
    search_fields = ('name', 'institution', 'user__username', 'user__email')


@admin.register(QuizResult)
class QuizResultAdmin(admin.ModelAdmin):
    list_display = ('participant', 'quiz', 'score', 'total_questions', 'submitted_at')
    list_filter = ('quiz', 'submitted_at')
    search_fields = ('participant__name', 'quiz__title')
