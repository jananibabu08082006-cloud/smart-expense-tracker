import csv
from django.http import HttpResponse
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from datetime import timedelta
from .forms import ExpenseForm
from .utils import predict_category
from .models import Expense


@login_required
def dashboard(request):
    filter_type = request.GET.get('filter', 'all')
    expenses = Expense.objects.filter(user=request.user)

    today = timezone.now().date()
    if filter_type == 'today':
        expenses = expenses.filter(date=today)
    elif filter_type == 'week':
        start_week = today - timedelta(days=today.weekday())
        expenses = expenses.filter(date__gte=start_week)
    elif filter_type == 'month':
        expenses = expenses.filter(date__year=today.year, date__month=today.month)

    expenses = expenses.order_by('-date')

    category_totals = {}
    for expense in expenses:
        category_totals[expense.category] = category_totals.get(expense.category, 0) + float(expense.amount)

    context = {
        'expenses': expenses,
        'filter_type': filter_type,
        'chart_labels': list(category_totals.keys()),
        'chart_data': list(category_totals.values()),
    }
    return render(request, 'tracker/dashboard.html', context)


@login_required
def add_expense(request):
    if request.method == 'POST':
        form = ExpenseForm(request.POST)
        if form.is_valid():
            expense = form.save(commit=False)
            expense.user = request.user
            if not expense.category:
                expense.category = predict_category(expense.description)
            expense.save()
            return redirect('dashboard')
    else:
        form = ExpenseForm()
    return render(request, 'tracker/add_expense.html', {'form': form})
@login_required
def edit_expense(request, expense_id):
    expense = Expense.objects.get(id=expense_id, user=request.user)
    if request.method == 'POST':
        form = ExpenseForm(request.POST, instance=expense)
        if form.is_valid():
            form.save()
            return redirect('dashboard')
    else:
        form = ExpenseForm(instance=expense)
    return render(request, 'tracker/edit_expense.html', {'form': form})


@login_required
def delete_expense(request, expense_id):
    expense = Expense.objects.get(id=expense_id, user=request.user)
    if request.method == 'POST':
        expense.delete()
        return redirect('dashboard')
    return render(request, 'tracker/delete_expense.html', {'expense': expense})
@login_required
def export_csv(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="expenses.csv"'

    writer = csv.writer(response)
    writer.writerow(['Description', 'Amount', 'Category', 'Date', 'Notes'])

    expenses = Expense.objects.filter(user=request.user).order_by('-date')
    for expense in expenses:
        writer.writerow([expense.description, expense.amount, expense.category, expense.date, expense.notes])

    return response