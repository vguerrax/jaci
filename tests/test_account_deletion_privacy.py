import subprocess


def test_deleted_account_cache_partition_isolated():
    subprocess.run(['node','--test','tests/js/account_deletion_cache.test.cjs'], check=True, timeout=20)


def test_callback_subject_is_removed_from_access_logs():
    import logging
    from app.utils.password_privacy import PasswordLogFilter
    record = logging.LogRecord('uvicorn.access', logging.INFO, '', 1, '%s',
        ('/internal/users/00000000-0000-0000-0000-000000000008',), None)
    PasswordLogFilter().filter(record)
    assert '00000000-' not in record.getMessage()
