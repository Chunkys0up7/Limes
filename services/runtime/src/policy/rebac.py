"""In-process ReBAC table for ethical wall enforcement.

Exposes the same check(user, relation, object) interface as OpenFGA
so it can be swapped out when multi-tenant isolation is needed.
"""

from dataclasses import dataclass, field


@dataclass
class Relation:
    subject: str
    relation: str
    object: str


class ReBAC:
    def __init__(self) -> None:
        self._relations: list[Relation] = []

    def add_relation(self, subject: str, relation: str, object_: str) -> None:
        self._relations.append(Relation(subject=subject, relation=relation, object=object_))

    def check(self, user: str, relation: str, object_: str) -> bool:
        if relation == "access":
            return self._check_access(user, object_)
        return self._has_relation(user, relation, object_)

    def _check_access(self, user: str, object_: str) -> bool:
        wall_groups = [
            r.object
            for r in self._relations
            if r.subject == object_ and r.relation == "protected_by"
        ]

        if not wall_groups:
            return True

        user_groups = {
            r.object for r in self._relations if r.subject == user and r.relation == "member"
        }

        return any(wg in user_groups for wg in wall_groups)

    def _has_relation(self, subject: str, relation: str, object_: str) -> bool:
        return any(
            r.subject == subject and r.relation == relation and r.object == object_
            for r in self._relations
        )
