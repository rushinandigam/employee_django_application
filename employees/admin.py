from django.contrib import admin

from .models import Employee


# The @admin.register decorator tells Django: "manage Employee in the admin,
# using the settings in this class." It's the same as admin.site.register(Employee, EmployeeAdmin).
@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    # COLUMNS shown in the table (the change-list page). Each entry is a model
    # field name (or a method). Without this, the admin only shows __str__.
    list_display = (
        'employee_id',
        'full_name',      # this is the @property we defined on the model
        'email',
        'department',
        'designation',
        'salary',
        'joining_date',
    )

    # SEARCH BAR: a text box that runs a query across these fields.
    # `icontains` (case-insensitive partial match) is used automatically.
    search_fields = ('employee_id', 'first_name', 'last_name', 'email')

    # FILTER SIDEBAR: clickable filters on the right. Great for categorical fields.
    list_filter = ('department', 'joining_date')

    # SORTING: default order of the table. '-joining_date' = newest first.
    ordering = ('-joining_date',)

    # Turn these columns into clickable links to the edit page.
    list_display_links = ('employee_id', 'full_name')

    # A date drill-down navigation bar at the top of the list.
    date_hierarchy = 'joining_date'

    # How many rows per page in the admin.
    list_per_page = 25

    # These auto-managed timestamps should be visible but NOT editable.
    readonly_fields = ('created_at', 'updated_at')
