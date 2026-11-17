from dataclasses import dataclass
from uuid import UUID

from sqlalchemy import CTE, exists, select
from sqlalchemy.engine import Row
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import aliased
from sqlalchemy.sql.base import ExecutableOption

from app.core.field_types.base import NodeType
from app.db.repository import BaseRepository
from app.features.site.models import Site

from .models import Node


@dataclass
class NodeQueryResult:
    node: Node
    has_children: bool


async def _site_tree(node_id: UUID) -> CTE:
    site_tree = (
        select(
            Node.id.label("node_id"),
            Node.parent_id.label("parent_id"),
            Node.node_type.label("node_type"),
        )
        .where(Node.id == select(Node.parent_id).where(Node.id == node_id).scalar_subquery())
        .cte("site_tree", recursive=True)
    )

    site_tree = site_tree.union_all(
        select(
            Node.id,
            Node.parent_id,
            Node.node_type,
        ).join(
            site_tree,
            Node.id == site_tree.c.parent_id,
        )
    )

    return site_tree


class NodeRepository(BaseRepository[Node]):
    def __init__(self, db: AsyncSession):
        super().__init__(db, Node)

    def _node_query(self):
        """Base Node query including derived node properties."""
        child = aliased(Node)

        return select(
            Node,
            exists(select(1).where(child.parent_id == Node.id)).label("has_children"),
        )

    def _to_query_result(self, row: Row[Node, bool]) -> NodeQueryResult:
        node, has_children = row

        return NodeQueryResult(
            node=node,
            has_children=has_children,
        )

    async def has_children(self, id: UUID, *options: ExecutableOption) -> bool:
        stmt = select(exists().where(self.model.parent_id == id))
        if options:
            stmt = stmt.options(*options)
        result = await self.db.execute(stmt)

        return bool(result.scalar())

    async def get_by_id_with_has_children(
        self, id: UUID, *options: ExecutableOption
    ) -> NodeQueryResult | None:
        stmt = self._node_query().where(self.model.id == id)
        if options:
            stmt = stmt.options(*options)
        result = await self.db.execute(stmt)
        row = result.one_or_none()
        if row is None:
            return None

        return self._to_query_result(row)

    async def get_all_by_ids(
        self, ids: list[UUID], *options: ExecutableOption
    ) -> list[NodeQueryResult]:
        stmt = self._node_query().where(self.model.id.in_(ids))
        if options:
            stmt = stmt.options(*options)
        result = await self.db.execute(stmt)
        rows = result.all()

        return [self._to_query_result(row) for row in rows]

    async def get_all_by_paths(
        self, paths: list[str], *options: ExecutableOption
    ) -> list[NodeQueryResult]:
        stmt = self._node_query().where(self.model.path.in_(paths))
        if options:
            stmt = stmt.options(*options)
        result = await self.db.execute(stmt)
        rows = result.all()

        return [self._to_query_result(row) for row in rows]

    async def get_by_path(self, path: str, *options: ExecutableOption) -> NodeQueryResult | None:
        stmt = self._node_query().where(self.model.path == path)
        if options:
            stmt = stmt.options(*options)
        result = await self.db.execute(stmt)

        row = result.one_or_none()
        if row is None:
            return None

        return self._to_query_result(row)

    async def get_by_paths(
        self, paths: list[str], *options: ExecutableOption
    ) -> list[NodeQueryResult]:
        stmt = self._node_query().where(self.model.path.in_(paths))
        if options:
            stmt = stmt.options(*options)
        result = await self.db.execute(stmt)
        rows = result.all()

        return [self._to_query_result(row) for row in rows]

    async def get_children(
        self, id: UUID | None, *options: ExecutableOption
    ) -> list[NodeQueryResult]:
        stmt = self._node_query().where(self.model.parent_id == id).order_by(self.model.sort_order)
        if options:
            stmt = stmt.options(*options)
        result = await self.db.execute(stmt)
        rows = result.all()

        return [self._to_query_result(row) for row in rows]

    async def has_sibling_with_name(
        self, node: Node, new_name: str, parent_id: UUID | None
    ) -> bool:
        stmt = (
            select(self.model.id)
            .where(
                self.model.parent_id == (parent_id or node.parent_id),
                self.model.name == new_name,
                self.model.id != node.id,
            )
            .limit(1)
        )
        result = await self.db.scalar(stmt)
        return result is not None

    async def get_descendants(self, item_path: str) -> list[NodeQueryResult]:
        stmt = (
            self._node_query()
            .where(self.model.path.like(f"{item_path}/%"))
            .order_by(self.model.path)
            .order_by(self.model.sort_order)
        )
        result = await self.db.execute(stmt)
        rows = result.all()

        return [self._to_query_result(row) for row in rows]

    async def is_name_available(self, parent_id: UUID, name: str) -> bool:
        """Returns true if name is available or else False."""
        stmt = (
            select(self.model.name)
            .where(self.model.parent_id == parent_id, self.model.name == name)
            .limit(1)
        )
        result = await self.db.scalar(stmt)
        return result is None

    async def delete_all(self, nodes: list[Node]) -> None:
        for node in nodes:
            await self.db.delete(node)

    async def get_ancestor_site(self, node_id: UUID) -> Site | None:
        site_tree = await _site_tree(node_id)

        stmt = (
            select(Site)
            .join(site_tree, Site.node_id == site_tree.c.node_id)
            .where(site_tree.c.node_type == NodeType.SITE)
            .limit(1)
        )

        return await self.db.scalar(stmt)
