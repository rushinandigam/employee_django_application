from django.db import models
from django.urls import reverse


class Employee(models.Model):
    """One row in this table = one employee.

    NOTE: Django automatically creates the primary key `id` (an auto-incrementing
    integer) for us, so we do NOT declare it here. `employee_id` below is a separate,
    human-friendly business code like "EMP001".
    """

    # A fixed menu of departments. Using `choices` gives us a dropdown in forms
    # and the admin, and prevents typos like "Eng" vs "Engineering".
    DEPARTMENT_CHOICES = [
        ('Engineering', 'Engineering'),
        ('Sales', 'Sales'),
        ('Marketing', 'Marketing'),
        ('Human Resources', 'Human Resources'),
        ('Finance', 'Finance'),
        ('Operations', 'Operations'),
        ('Support', 'Support'),
    ]

    # CharField = short text. `unique=True` => no two employees share this code.
    employee_id = models.CharField(max_length=20, unique=True)

    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)

    # EmailField validates that the value looks like an email address.
    email = models.EmailField(unique=True)

    phone = models.CharField(max_length=20)

    department = models.CharField(max_length=50, choices=DEPARTMENT_CHOICES)
    designation = models.CharField(max_length=100)  # job title, e.g. "Backend Developer"

    # DecimalField = exact numbers (never use FloatField for money — rounding errors).
    # max_digits = total digits; decimal_places = digits after the dot. => up to 99,999,999.99
    salary = models.DecimalField(max_digits=10, decimal_places=2)

    joining_date = models.DateField()

    # ImageField needs the Pillow library (already installed). Files upload into
    # MEDIA_ROOT/profile_pics/. blank/null=True make it optional.
    profile_picture = models.ImageField(
        upload_to='profile_pics/', blank=True, null=True
    )

    # auto_now_add => set ONCE when the row is created.
    created_at = models.DateTimeField(auto_now_add=True)
    # auto_now => updated EVERY time the row is saved.
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        # Default ordering for queries: newest hires first.
        ordering = ['-joining_date']

    def __str__(self):
        """Human-readable label shown in the admin and shell."""
        return f"{self.employee_id} - {self.first_name} {self.last_name}"

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"

    def get_absolute_url(self):
        """The canonical URL for one employee. Lets us call obj.get_absolute_url()
        in templates and redirects instead of hard-coding paths."""
        return reverse('employee_detail', kwargs={'pk': self.pk})
