from collections import defaultdict
from dataclasses import dataclass
from typing import Optional

TOMBSTONE = object()


@dataclass
class VersionedValue:
    value: object
    version: int


def get_statements(filename: str):
    with open(filename, "r") as f:
        for line in f:
            yield line.strip()


# GET key1 1 -> sample line
def process_line(line: str):
    return line.split(" ")


FILENAME = "input.txt"


class KVStore:
    def __init__(self):
        self._put_version = 1
        self.store = defaultdict(list)

    def put(self, key: str, value: object) -> int:
        self.store[key].append(VersionedValue(value, self._put_version))
        version = self._put_version
        self._put_version += 1
        return version

    def get(self, key: str) -> Optional[object]:  # object or none
        if key not in self.store:
            return None
        value = self.store[key][-1].value
        return value if value != TOMBSTONE else None

    def get_with_version_linear(self, k: str, version: int) -> Optional[object]:
        """Uses direct scan to find value T(N) -> 0(N)"""
        if k not in self.store:
            return None

        values = self.store[k]
        i = len(values) - 1
        while i >= 0 and version > values[i].version:
            i -= 1
        if i < 0:
            return None
        return values[i].value if values[i].value != TOMBSTONE else None

    def get_with_version(self, k: str, version: int) -> Optional[object]:
        """Return value for largest version <= requested version"""
        if k not in self.store:
            return None

        value = self.store[k]
        l, r = 0, len(value) - 1
        key = None
        while l <= r:
            mid = (l + r) // 2
            if value[mid].version <= version:
                key = value[mid].value
                l = mid + 1
            else:
                r = mid - 1
        return key if key != TOMBSTONE else None

    def delete(self, key: str):
        if key in self.store:
            self.put(key, TOMBSTONE)


def handle_command(kvstore, components):
    command = components[0]
    key = components[1]

    if command == "PUT":
        res = kvstore.put(key, int(components[2]))
        print(f"PUT(#{res}) {key} = {components[2]}")
    elif command == "GET":
        if len(components) == 3:
            res = kvstore.get_with_version(key, int(components[2]))
            version_label = components[2]
        else:
            res = kvstore.get(key)
            version_label = "latest"

        if res is None:
            print(f"GET {key}(@{version_label}) = <NULL>")
        else:
            print(f"GET {key}(@{version_label}) = {res}")


def main():
    kvstore = KVStore()
    for line in get_statements(FILENAME):
        components = process_line(line)
        output = handle_command(kvstore, components)
        print(output)


if __name__ == "__main__":
    main()
