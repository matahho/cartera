from django.conf import settings


class DatabaseRouter:
    """
    The database router that determines the right database for the read/write queries
    and controls the action flows.

        bourse_core_models:
            The models that are not stored in the local database and thus, should be read from `bourse_core_db`.

        bourse_core_relational_models:
            By default, it is not allowed to make inter-database relations in Django. However, some exemptions
            might exist. The router will allow relation between the local models and those remote models present
            in `bourse_core_relational_models`.

        bourse_core_db:
            Database name for the remote database.

        default_db:
            Database name for the local database.
    """
    bourse_core_models = settings.COMPOSITE_MODELS
    bourse_core_relational_models = {'user'}
    bourse_core_db = settings.BOURSE_CORE_DB
    default_db = settings.DEFAULT_DB

    def db_for_read(self, model, **hints):
        """
        If `model` exists in `bourse_core_models`, the remote database should be returned. Otherwise, the
        local database.
        """
        if model._meta.model_name in self.bourse_core_models:
            return self.bourse_core_db
        return self.default_db

    def db_for_write(self, model, **hints):
        """
        Same as the above function. However, the database user for access to the remote database will
        not probably be entitled to run write queries.
        """
        if model._meta.model_name in self.bourse_core_models:
            return self.bourse_core_db
        return self.default_db

    def allow_relation(self, obj1, obj2, **hints):
        """
        If either one of `obj1` and `obj2` exist in `bourse_core_relational_models`, return true; otherwise
        the default Django policy will be applied.
        """
        # in case of using the test case runner we would allow the relation
        if settings.IS_TEST_ENVIRONMENT:
            return True
        if {obj1._meta.model_name, obj2._meta.model_name} & self.bourse_core_relational_models:
            return True
        return None

    def allow_migrate(self, db, app_label, model_name=None, **hints):
        """
        Determines if migrating `model_name` on `db` is allowed. Effectively, it prevents
        remote models from being migrated to the local database.
        """
        if settings.IS_TEST_ENVIRONMENT:
            return True
        if model_name in self.bourse_core_models:
            return db == self.bourse_core_db
        return None
