"""Shared role tables (APP_USER, APP_ROLE, APP_USER_ROLE). Owned by the institution, never migrated here."""

from django.db import models


class UserRecord(models.Model):
    id_user = models.BigIntegerField(primary_key=True, db_column="ID_USER")
    username = models.CharField(max_length=255, unique=True, db_column="USERNAME")

    class Meta:
        managed = False
        db_table = "APP_USER"

    def __str__(self) -> str:
        return self.username


class Role(models.Model):
    id_role = models.BigIntegerField(primary_key=True, db_column="ID_ROLE")
    authority = models.CharField(max_length=255, db_column="AUTHORITY")
    project = models.CharField(max_length=255, null=True, db_column="PROJECT")  # noqa: DJ001 (shared table)

    class Meta:
        managed = False
        db_table = "APP_ROLE"

    def __str__(self) -> str:
        return self.authority


class UserRole(models.Model):
    pk = models.CompositePrimaryKey("id_user", "id_role")
    id_user = models.ForeignKey(UserRecord, on_delete=models.DO_NOTHING, db_column="ID_USER", related_name="user_roles")
    id_role = models.ForeignKey(Role, on_delete=models.DO_NOTHING, db_column="ID_ROLE", related_name="user_roles")

    class Meta:
        managed = False
        db_table = "APP_USER_ROLE"

    def __str__(self) -> str:
        return f"{self.id_user_id}:{self.id_role_id}"
