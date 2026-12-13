from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.conf import settings


# Stores enquiries sent through the public contact form.
class ContactMessage(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    subject = models.CharField(max_length=160)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.subject} — {self.name}"

class Category(models.Model):
    name = models.CharField(max_length=80)
    description = models.CharField(max_length=220, blank=True)

    parent = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="subcategories",
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        if self.parent:
            return f"{self.parent.name} / {self.name}"
        return self.name

class CatalogItem(models.Model):
    class ItemType(models.TextChoices):
        MEMBERSHIP = "membership", "Membership"
        GEAR = "gear", "Gear"

    name = models.CharField(max_length=120)
    description = models.TextField()
    item_type = models.CharField(max_length=16, choices=ItemType.choices)

    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name="items",
    )

    price = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        validators=[MinValueValidator(0)],
    )
    image = models.ImageField(upload_to="catalog/")

    # This will let visitors filter gear
    color = models.CharField(max_length=40, blank=True)
    sizes = models.CharField(max_length=120, blank=True)
    stock = models.PositiveIntegerField(default=0)

    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

class Profile(models.Model):
    class Role(models.TextChoices):
        VISITOR = "visitor", "Visitor"
        MEMBER = "member", "Member"
        POWER_USER = "power_user", "Power user"
        OWNER = "owner", "Business owner"
        SUPER_ADMIN = "super_admin", "Super power user"

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",
    )
    role = models.CharField(
        max_length=16,
        choices=Role.choices,
        default=Role.MEMBER,
    )
    phone = models.CharField(max_length=30, blank=True)

    membership_plan = models.ForeignKey(
        "CatalogItem",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="current_members",
    )
    membership_until = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.user.username} ({self.get_role_display()})"

class Rating(models.Model):
    item = models.ForeignKey(
        CatalogItem,
        on_delete=models.CASCADE,
        related_name="ratings",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="item_ratings",
    )
    score = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["item", "user"],
                name="one_rating_per_user_per_item",
            )
        ]

    def __str__(self):
        return f"{self.item.name}: {self.score}/5"