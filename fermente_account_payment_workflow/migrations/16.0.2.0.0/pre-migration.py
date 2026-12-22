# Copyright (C) 2026 - Today: GRAP (http://www.grap.coop)
# @author: Sylvain LE GAL
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl.html).

from openupgradelib import openupgrade


@openupgrade.migrate()
def migrate(env, version):
    openupgrade.logged_query(
        env.cr,
        """
        UPDATE account_move am
            SET to_check = true
            FROM account_payment ap
            WHERE ap.move_id = am.id
            AND ap.is_checked = false;
        """,
    )

    openupgrade.rename_columns(
        env.cr,
        {
            "account_move": [("is_payment_checked", False)],
            "account_payment": [("is_checked", False)],
        },
    )
