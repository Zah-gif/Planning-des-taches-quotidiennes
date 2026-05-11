from datetime import date, timedelta
from django.contrib.auth.models import User
from django.db.models import Q
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenObtainPairView

from .models import Category, Task, Habit, HabitLog
from .serializers import (
    RegisterSerializer, CustomTokenSerializer, UserSerializer,
    CategorySerializer, TaskSerializer, HabitSerializer,
)


class CustomTokenView(TokenObtainPairView):
    serializer_class = CustomTokenSerializer


@api_view(['POST'])
@permission_classes([AllowAny])
def register(request):
    serializer = RegisterSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET', 'PUT'])
@permission_classes([IsAuthenticated])
def me(request):
    if request.method == 'GET':
        return Response(UserSerializer(request.user).data)

    user = request.user
    user.first_name = request.data.get('first_name', user.first_name)
    user.last_name  = request.data.get('last_name',  user.last_name)
    user.email      = request.data.get('email',      user.email)
    user.save()
    return Response(UserSerializer(user).data)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def change_password(request):
    user = request.user
    old = request.data.get('old_password', '')
    new = request.data.get('new_password', '')

    if not user.check_password(old):
        return Response({'error': 'Mot de passe actuel incorrect.'}, status=status.HTTP_400_BAD_REQUEST)
    if len(new) < 6:
        return Response({'error': 'Le nouveau mot de passe doit faire au moins 6 caractères.'}, status=status.HTTP_400_BAD_REQUEST)

    user.set_password(new)
    user.save()
    return Response({'detail': 'Mot de passe modifié avec succès.'})


# ── Categories ────────────────────────────────────────────────────────────────

@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def category_list(request):
    if request.method == 'GET':
        cats = Category.objects.filter(user=request.user)
        return Response(CategorySerializer(cats, many=True).data)

    serializer = CategorySerializer(data=request.data)
    if serializer.is_valid():
        serializer.save(user=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['PUT', 'DELETE'])
@permission_classes([IsAuthenticated])
def category_detail(request, pk):
    try:
        cat = Category.objects.get(pk=pk, user=request.user)
    except Category.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)

    if request.method == 'PUT':
        serializer = CategorySerializer(cat, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    cat.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)


# ── Tasks ─────────────────────────────────────────────────────────────────────

@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def task_list(request):
    if request.method == 'GET':
        qs = Task.objects.filter(user=request.user)

        status_filter = request.query_params.get('status')
        priority_filter = request.query_params.get('priority')
        category_filter = request.query_params.get('category')
        date_filter = request.query_params.get('date')
        search = request.query_params.get('search')
        overdue = request.query_params.get('overdue')

        if status_filter:
            qs = qs.filter(status=status_filter)
        if priority_filter:
            qs = qs.filter(priority=priority_filter)
        if category_filter:
            qs = qs.filter(category_id=category_filter)
        if date_filter:
            qs = qs.filter(due_date=date_filter)
        if search:
            qs = qs.filter(Q(title__icontains=search) | Q(description__icontains=search))
        if overdue == 'true':
            qs = qs.filter(due_date__lt=date.today(), status__in=['todo', 'in_progress'])

        return Response(TaskSerializer(qs, many=True).data)

    serializer = TaskSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save(user=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET', 'PUT', 'DELETE'])
@permission_classes([IsAuthenticated])
def task_detail(request, pk):
    try:
        task = Task.objects.get(pk=pk, user=request.user)
    except Task.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        return Response(TaskSerializer(task).data)

    if request.method == 'PUT':
        serializer = TaskSerializer(task, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    task.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(['PATCH'])
@permission_classes([IsAuthenticated])
def task_toggle(request, pk):
    try:
        task = Task.objects.get(pk=pk, user=request.user)
    except Task.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)

    task.status = 'todo' if task.status == 'done' else 'done'
    task.save()
    return Response(TaskSerializer(task).data)


# ── Habits ────────────────────────────────────────────────────────────────────

@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def habit_list(request):
    if request.method == 'GET':
        habits = Habit.objects.filter(user=request.user)
        return Response(HabitSerializer(habits, many=True).data)

    serializer = HabitSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save(user=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def habit_detail(request, pk):
    try:
        habit = Habit.objects.get(pk=pk, user=request.user)
    except Habit.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)
    habit.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def habit_toggle(request, pk):
    try:
        habit = Habit.objects.get(pk=pk, user=request.user)
    except Habit.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)

    today = date.today()
    log, created = HabitLog.objects.get_or_create(habit=habit, date=today)
    if not created:
        log.delete()
        return Response({'done_today': False})
    return Response({'done_today': True})


# ── Stats ─────────────────────────────────────────────────────────────────────

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def stats(request):
    user = request.user
    today = date.today()

    tasks = Task.objects.filter(user=user)
    habits = Habit.objects.filter(user=user)

    return Response({
        'total_tasks': tasks.count(),
        'done_tasks': tasks.filter(status='done').count(),
        'todo_tasks': tasks.filter(status='todo').count(),
        'in_progress_tasks': tasks.filter(status='in_progress').count(),
        'today_tasks': tasks.filter(due_date=today).count(),
        'overdue_tasks': tasks.filter(due_date__lt=today, status__in=['todo', 'in_progress']).count(),
        'total_habits': habits.count(),
        'habits_done_today': HabitLog.objects.filter(habit__user=user, date=today).count(),
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def detailed_stats(request):
    user = request.user
    today = date.today()

    # Tâches des 7 derniers jours (terminées par jour)
    tasks_by_day = []
    for i in range(6, -1, -1):
        d = today - timedelta(days=i)
        count = Task.objects.filter(
            user=user, status='done', updated_at__date=d
        ).count()
        tasks_by_day.append({'date': d.strftime('%d/%m'), 'count': count})

    # Habitudes des 7 derniers jours (ratio complétées/total)
    habits_by_day = []
    total_habits = user.habits.count()
    for i in range(6, -1, -1):
        d = today - timedelta(days=i)
        done = HabitLog.objects.filter(habit__user=user, date=d).count()
        habits_by_day.append({
            'date': d.strftime('%d/%m'),
            'done': done,
            'total': total_habits,
            'pct': round((done / total_habits * 100) if total_habits else 0),
        })

    # Répartition par priorité
    tasks = Task.objects.filter(user=user)
    by_priority = {
        'high':   tasks.filter(priority='high').count(),
        'medium': tasks.filter(priority='medium').count(),
        'low':    tasks.filter(priority='low').count(),
    }

    # Répartition par catégorie (top 5)
    from django.db.models import Count
    by_category = list(
        Task.objects.filter(user=user, category__isnull=False)
        .values('category__name', 'category__color')
        .annotate(count=Count('id'))
        .order_by('-count')[:5]
    )

    return Response({
        'tasks_by_day':  tasks_by_day,
        'habits_by_day': habits_by_day,
        'by_priority':   by_priority,
        'by_category':   by_category,
        'completion_rate': round(
            (tasks.filter(status='done').count() / tasks.count() * 100) if tasks.count() else 0
        ),
    })
