# Copyright (C) 2024 - Today: GRAP (http://www.grap.coop)
# @author: Sylvain LE GAL (https://twitter.com/legalsylvain)
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl.html).

from openupgradelib import openupgrade


@openupgrade.migrate(use_env=True)
def migrate(env, version):
    # Unlink obsolete 181xxx accounts
    openupgrade.logged_query(
        env.cr,
        """
        DELETE
            FROM account_account
            WHERE code ilike '181___'
            AND id not in (
                SELECT distinct(account_id)
                FROM account_move_line
                WHERE account_id is not null
            );
        """,
    )

    # Do not export partner suffix for 181 account
    # (grap customization)
    openupgrade.logged_query(
        env.cr,
        """
         UPDATE account_account
            SET export_add_partner_suffix = false
            WHERE code = '181';
        """,
    )
