"""Follower composition and enumeration, ordered from front to rear."""
from dataclasses import dataclass
from itertools import combinations, product


@dataclass(frozen=True)
class Platoon:
    followers: tuple[str, ...]

    def __post_init__(self):
        if isinstance(self.followers, str):
            raise ValueError('followers must be a sequence of model names')
        followers = tuple(str(model).lower() for model in self.followers)
        if not followers or any(model not in ('idm', 'acc') for model in followers):
            raise ValueError('followers must contain at least one IDM or ACC model')
        object.__setattr__(self, 'followers', followers)

    @property
    def name(self) -> str:
        return '-'.join(self.followers)

    @property
    def acc_count(self) -> int:
        return self.followers.count('acc')

    @property
    def idm_count(self) -> int:
        return self.followers.count('idm')

    @classmethod
    def all_arrangements(cls, follower_count: int):
        if follower_count < 1:
            raise ValueError('follower_count must be positive')
        return tuple(cls(models) for models in product(('idm', 'acc'), repeat=follower_count))

    @classmethod
    def with_counts(cls, idm_count: int, acc_count: int):
        """Return every ordering for the given numbers of followers."""
        if not isinstance(idm_count, int) or not isinstance(acc_count, int) or min(idm_count, acc_count) < 0 or idm_count + acc_count < 1:
            raise ValueError('counts must be nonnegative integers with a positive total')
        n = idm_count + acc_count
        arrangements = []
        for positions in combinations(range(n), acc_count):
            arrangements.append(cls(tuple('acc' if i in positions else 'idm' for i in range(n))))
        return tuple(arrangements)
