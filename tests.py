from versioned_kv_store import KVStore


class TestKVStorePut:
    def test_put_returns_incrementing_versions(self):
        kvstore = KVStore()
        assert kvstore.put("key1", 1) == 1
        assert kvstore.put("key2", 2) == 2

    def test_put_same_key_returns_new_versions(self):
        kvstore = KVStore()
        kvstore.put("key1", 1)
        assert kvstore.put("key1", 2) == 2
        assert kvstore.put("key1", 3) == 3


class TestKVStoreGet:
    def test_get_missing_key_returns_none(self):
        kvstore = KVStore()
        assert kvstore.get("nonexistent") is None

    def test_get_returns_latest_value(self):
        kvstore = KVStore()
        kvstore.put("key1", 1)
        kvstore.put("key1", 2)
        assert kvstore.get("key1") == 2

    def test_get_after_delete_returns_none(self):
        kvstore = KVStore()
        kvstore.put("key1", 1)
        kvstore.delete("key1")
        assert kvstore.get("key1") is None


class TestKVStoreGetWithVersion:
    def test_get_with_version_missing_key_returns_none(self):
        kvstore = KVStore()
        assert kvstore.get_with_version("missing", 1) is None

    def test_get_with_version_exact_match(self):
        kvstore = KVStore()
        kvstore.put("key1", 10)  # version 1
        kvstore.put("key1", 20)  # version 2
        assert kvstore.get_with_version("key1", 1) == 10
        assert kvstore.get_with_version("key1", 2) == 20

    def test_get_with_version_returns_largest_version_lte_requested(self):
        kvstore = KVStore()
        kvstore.put("key1", 10)  # v1
        kvstore.put("key1", 20)  # v2
        kvstore.put("key1", 30)  # v3
        # Version 4 doesn't exist, should return v3
        assert kvstore.get_with_version("key1", 5) == 30

    def test_get_with_version_before_any_put_returns_none(self):
        kvstore = KVStore()
        kvstore.put("key1", 10)  # v1
        assert kvstore.get_with_version("key1", 0) is None

    def test_get_with_version_after_delete(self):
        kvstore = KVStore()
        kvstore.put("key1", 10)  # v1
        kvstore.put("key1", 20)  # v2
        kvstore.delete("key1")   # v3 (tombstone)
        assert kvstore.get_with_version("key1", 2) == 20
        assert kvstore.get_with_version("key1", 3) is None