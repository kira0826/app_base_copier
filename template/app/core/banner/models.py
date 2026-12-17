"""Read-only Banner tables (SPBPERS, SPRIDEN, GORIROL, ZSRFOTOS). Never migrated here."""

from typing import ClassVar

from django.db import models


class Person(models.Model):
    pidm = models.IntegerField(primary_key=True, db_column="SPBPERS_PIDM")
    id_card = models.CharField(max_length=60, null=True, db_column="SPBPERS_SSN")  # noqa: DJ001
    legal_name = models.CharField(max_length=120, null=True, db_column="SPBPERS_LEGAL_NAME")  # noqa: DJ001

    class Meta:
        managed = False
        db_table = "SPBPERS"

    def __str__(self) -> str:
        return str(self.pidm)


class CurrentSpridenManager(models.Manager["Spriden"]):
    def get_queryset(self) -> models.QuerySet[Spriden]:
        return super().get_queryset().filter(change_ind__isnull=True)


class Spriden(models.Model):
    """Current identity row per PIDM (SPRIDEN_CHANGE_IND IS NULL), like @SQLRestriction on ID."""

    pidm = models.IntegerField(primary_key=True, db_column="SPRIDEN_PIDM")
    change_ind = models.CharField(max_length=1, null=True, db_column="SPRIDEN_CHANGE_IND")  # noqa: DJ001
    code = models.CharField(max_length=9, null=True, db_column="SPRIDEN_ID")  # noqa: DJ001
    first_name = models.CharField(max_length=60, null=True, db_column="SPRIDEN_FIRST_NAME")  # noqa: DJ001
    middle_name = models.CharField(max_length=60, null=True, db_column="SPRIDEN_MI")  # noqa: DJ001
    last_name = models.CharField(max_length=60, null=True, db_column="SPRIDEN_LAST_NAME")  # noqa: DJ001

    objects: ClassVar[CurrentSpridenManager] = CurrentSpridenManager()

    class Meta:
        managed = False
        db_table = "SPRIDEN"

    def __str__(self) -> str:
        return self.code or str(self.pidm)


class Audience(models.Model):
    pk = models.CompositePrimaryKey("pidm", "role_group", "role")
    pidm = models.IntegerField(db_column="GORIROL_PIDM")
    role_group = models.CharField(max_length=30, db_column="GORIROL_ROLE_GROUP")
    role = models.CharField(max_length=30, db_column="GORIROL_ROLE")

    class Meta:
        managed = False
        db_table = "GORIROL"

    def __str__(self) -> str:
        return self.role


class ActivePhotoManager(models.Manager["Photo"]):
    def get_queryset(self) -> models.QuerySet[Photo]:
        return super().get_queryset().filter(activa="A")


class Photo(models.Model):
    pk = models.CompositePrimaryKey("nombre", "consecutivo")
    nombre = models.CharField(max_length=60, db_column="NOMBRE")
    consecutivo = models.IntegerField(db_column="CONSECUTIVO")
    activa = models.CharField(max_length=1, null=True, db_column="ACTIVA")  # noqa: DJ001
    foto = models.BinaryField(null=True, db_column="FOTO")

    objects: ClassVar[ActivePhotoManager] = ActivePhotoManager()
    all_objects: ClassVar[models.Manager[Photo]] = models.Manager()

    class Meta:
        managed = False
        db_table = "ZSRFOTOS"
        default_manager_name = "objects"

    def __str__(self) -> str:
        return f"{self.nombre}#{self.consecutivo}"
