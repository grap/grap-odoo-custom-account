# Copyright (C) 2026 - Today: Sylvain LE GAL (http://www.grap.coop)
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl.html).

from odoo import fields, models


class AccountJournal(models.Model):
    _inherit = "account.journal"

    new_move_to_check = fields.Boolean(
        help="If enable, new moves will be mark as 'To Check'"
        " if there are not created by accountant"
    )
