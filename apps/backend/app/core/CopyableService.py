from abc import ABC, abstractmethod
from dataclasses import dataclass
from uuid import UUID

from app.core.field_types.base import NodeType
from app.features.nodes.models import Node


@dataclass
class CopyContext:
    original_node_id: UUID
    new_node: Node

    parent_node_id: UUID


class CopyableService(ABC):
    node_types: frozenset[NodeType] = frozenset()

    @abstractmethod
    async def copy(self, context: CopyContext) -> None: ...
