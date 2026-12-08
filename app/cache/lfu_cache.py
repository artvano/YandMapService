class LFUCache():

    def __init__(self, capacity):
        self.data = {}
        if capacity <= 0:
            raise ValueError("Capacity must be greater then zero")
        self.capacity = capacity

    def get(
            self,
            iso2: str,
            city: str,
            width: int,
            height: int
    ) -> bytes | None:
        key = (iso2.upper(), city.strip().lower(), width, height)

        if key in self.data:
            self.data[key]["count_of_calls"] += 1

            return self.data[key]["content"]

    def put(self,
            iso2: str,
            city: str,
            width: int,
            height: int,
            content: bytes
    ) -> None:
        key = (iso2.upper(), city.strip().lower(), width, height)
        if key in self.data:
            self.data[key]["count_of_calls"] += 1
            return

        if len(self.data) == self.capacity:
            self._evict()

        self.data[key] = {
        "count_of_calls": 1,
        "content": content
        }

    def _evict(self) -> None:
        deletable_key = next(iter(self.data))

        for key in self.data:
            if self.data[key]["count_of_calls"] < self.data[deletable_key]["count_of_calls"]:
                deletable_key = key

        del self.data[deletable_key]

    def clear(self) -> None:
        self.data.clear()