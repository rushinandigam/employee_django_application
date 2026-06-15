from datetime import date

from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.paginator import Paginator
from django.db.models import Avg, Count, Q
from django.db.models.functions import TruncMonth
from django.shortcuts import get_object_or_404, redirect, render

from .forms import EmployeeForm
from .models import Employee


# AUTHORIZATION helper (ROLES). is_staff == "Admin" role. We treat everyone else
# (a logged-in user without staff rights) as the read-only "Employee" role.
# user_passes_test redirects to LOGIN_URL if the test fails.
def admin_required(view):
    return user_passes_test(lambda u: u.is_staff)(view)


# ----------------------------------------------------------------------------
# PHASE 4 — Employee list page (/employees/)
# ----------------------------------------------------------------------------
@login_required  # PHASE 9: anonymous users are bounced to the login page.
def employee_list(request):
    """Show all employees in a searchable, paginated table.

    QuerySet:  Employee.objects.all() returns a QuerySet — a LAZY, chainable
               description of a database query. No SQL runs until we iterate it
               (here, when the template loops over the page).
    ORM:       We never write SQL. `.filter(...)` builds a WHERE clause for us.
    """
    # request.GET is a dict-like of the URL's query string (?search=...&page=...).
    query = request.GET.get('search', '').strip()

    employees = Employee.objects.all()  # base QuerySet (ordered by the model's Meta)

    if query:
        # Q objects let us OR several conditions together. `icontains` = case-
        # insensitive "contains". This searches name / id / email / department.
        employees = employees.filter(
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query) |
            Q(employee_id__icontains=query) |
            Q(email__icontains=query) |
            Q(department__icontains=query)
        )

    # PAGINATION: chop the QuerySet into pages of 6 rows each.
    paginator = Paginator(employees, 6)
    page_number = request.GET.get('page')        # ?page=2
    page_obj = paginator.get_page(page_number)    # safe even if page is missing/invalid

    # CONTEXT: the dict of data passed to the template. Template keys = dict keys.
    context = {
        'page_obj': page_obj,
        'query': query,
        'total': employees.count(),
    }
    return render(request, 'employees/employee_list.html', context)


# ----------------------------------------------------------------------------
# PHASE 5 — Employee detail page (/employees/<pk>/)
# ----------------------------------------------------------------------------
@login_required
def employee_detail(request, pk):
    """Show one employee. `pk` comes from the URL (a URL parameter).

    get_object_or_404 fetches the row with that primary key, or raises a clean
    404 "Not Found" page if it doesn't exist — instead of a server error.
    """
    employee = get_object_or_404(Employee, pk=pk)
    return render(request, 'employees/employee_detail.html', {'employee': employee})


# ----------------------------------------------------------------------------
# PHASE 6 — CRUD: Create, Update, Delete
# ----------------------------------------------------------------------------
@admin_required  # ROLE: only Admins (is_staff) may create.
def employee_create(request):
    """CREATE. Demonstrates the classic GET vs POST pattern.

    GET  -> the user is just asking to SEE the blank form.
    POST -> the user SUBMITTED the form; we validate and save.
    """
    if request.method == 'POST':
        # request.FILES carries uploaded files (the profile picture).
        form = EmployeeForm(request.POST, request.FILES)
        if form.is_valid():                  # runs all field + model validation
            employee = form.save()           # writes a new row to the database
            messages.success(request, f'Employee {employee.full_name} created.')
            return redirect('employee_detail', pk=employee.pk)
        # If invalid, we fall through and re-render the form WITH error messages.
    else:
        form = EmployeeForm()                # blank form for the GET request

    return render(request, 'employees/employee_form.html',
                  {'form': form, 'title': 'Add Employee'})


@admin_required  # ROLE: only Admins may edit.
def employee_update(request, pk):
    """UPDATE. Same pattern, but we bind the form to an EXISTING instance."""
    employee = get_object_or_404(Employee, pk=pk)
    if request.method == 'POST':
        # `instance=employee` => save() UPDATEs this row instead of inserting.
        form = EmployeeForm(request.POST, request.FILES, instance=employee)
        if form.is_valid():
            form.save()
            messages.success(request, f'Employee {employee.full_name} updated.')
            return redirect('employee_detail', pk=employee.pk)
    else:
        form = EmployeeForm(instance=employee)  # form pre-filled with current data

    return render(request, 'employees/employee_form.html',
                  {'form': form, 'title': 'Edit Employee', 'employee': employee})


@admin_required  # ROLE: only Admins may delete.
def employee_delete(request, pk):
    """DELETE. We only delete on POST so a stray GET/link can't destroy data."""
    employee = get_object_or_404(Employee, pk=pk)
    if request.method == 'POST':
        name = employee.full_name
        employee.delete()
        messages.success(request, f'Employee {name} deleted.')
        return redirect('employee_list')
    # GET => show a confirmation page first.
    return render(request, 'employees/employee_confirm_delete.html', {'employee': employee})


# ----------------------------------------------------------------------------
# PHASE 7 & 8 — Dashboard (stats cards) + chart data
# ----------------------------------------------------------------------------
@login_required
def dashboard(request):
    """Aggregate statistics and the JSON-ready data for the charts.

    AGGREGATION: .aggregate() collapses a whole QuerySet into a single summary
    row (e.g. the average salary). .annotate() adds a computed value per GROUP.
    """
    today = date.today()

    total_employees = Employee.objects.count()
    department_count = Employee.objects.values('department').distinct().count()
    new_this_month = Employee.objects.filter(
        joining_date__year=today.year, joining_date__month=today.month
    ).count()
    avg_salary = Employee.objects.aggregate(avg=Avg('salary'))['avg'] or 0

    # --- Chart 1: employees per department (GROUP BY department, COUNT) ---
    dept_rows = (Employee.objects
                 .values('department')
                 .annotate(count=Count('id'))
                 .order_by('-count'))
    dept_labels = [r['department'] for r in dept_rows]
    dept_values = [r['count'] for r in dept_rows]

    # --- Chart 2: salary distribution into fixed buckets ---
    buckets = [
        ('< 70k', 0, 70000),
        ('70k-90k', 70000, 90000),
        ('90k-110k', 90000, 110000),
        ('110k+', 110000, 10**9),
    ]
    salary_labels = [b[0] for b in buckets]
    salary_values = [
        Employee.objects.filter(salary__gte=b[1], salary__lt=b[2]).count()
        for b in buckets
    ]

    # --- Chart 3: monthly joining trend (GROUP BY truncated month) ---
    month_rows = (Employee.objects
                  .annotate(month=TruncMonth('joining_date'))
                  .values('month')
                  .annotate(count=Count('id'))
                  .order_by('month'))
    trend_labels = [r['month'].strftime('%b %Y') for r in month_rows]
    trend_values = [r['count'] for r in month_rows]

    context = {
        'total_employees': total_employees,
        'department_count': department_count,
        'new_this_month': new_this_month,
        'avg_salary': round(avg_salary, 2),
        # These lists become JSON in the template via the |json_script filter.
        'dept_labels': dept_labels,
        'dept_values': dept_values,
        'salary_labels': salary_labels,
        'salary_values': salary_values,
        'trend_labels': trend_labels,
        'trend_values': trend_values,
    }
    return render(request, 'employees/dashboard.html', context)
