"""allow products without category

Revision ID: 2e18ea116aed
Revises:
Create Date: 2026-12-21 20:32:35.339729

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '2e18ea116aed'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    naming_convention = {
        "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s"
    }

    with op.batch_alter_table(
        "products", recreate="always", naming_convention=naming_convention
    ) as batch_op:

        batch_op.drop_constraint(
            "fk_products_category_id_categories", type_="foreignkey"
        )

        batch_op.alter_column("category_id", existing_type=sa.Integer(), nullable=True)

        batch_op.create_foreign_key(
            "fk_products_category_id_categories",
            "categories",
            ["category_id"],
            ["id"],
            ondelete="SET NULL",
        )


def downgrade() -> None:
    connection = op.get_bind()

    null_products = connection.execute(
        sa.text("SELECT COUNT(*) FROM products WHERE category_id IS NULL")
    ).scalar_one()

    if null_products > 0:
        raise RuntimeError("Cannot downgrade: products without a category exist.")

    naming_convention = {
        "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s"
    }

    with op.batch_alter_table(
        "products", recreate="always", naming_convention=naming_convention
    ) as batch_op:

        batch_op.drop_constraint(
            "fk_products_category_id_categories",
            type_="foreignkey",
        )

        batch_op.alter_column(
            "category_id",
            existing_type=sa.Integer(),
            nullable=False,
        )

        batch_op.create_foreign_key(
            "fk_products_category_id_categories",
            "categories",
            ["category_id"],
            ["id"],
        )
