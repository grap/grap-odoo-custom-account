# Copyright (C) 2026 - Today: Sylvain LE GAL (http://www.grap.coop)
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl.html).

from odoo import api, fields, models


class AccountMove(models.Model):
    _inherit = "account.move"

    to_check = fields.Boolean(groups="account.group_account_manager")

    @api.model_create_multi
    def create(self, vals_list):
        moves = super().create(vals_list)
        if not self.user_has_groups("account.group_account_manager"):
            moves.sudo().filtered(lambda x: x.journal_id.new_move_to_check).write(
                {"to_check": True}
            )
        return moves
