# Copyright (C) 2015 - Today: GRAP (http://www.grap.coop)
# @author: Julien WESTE
# @author: Sylvain LE GAL (https://twitter.com/legalsylvain)
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl.html).


from odoo import fields, models


class WizardAccountUnexport(models.TransientModel):
    _name = "wizard.account.unexport"
    _description = "Account Unexport Wizard"

    exported_move_qty = fields.Integer(
        default=lambda s: s._default_exported_move_qty(), readonly=True
    )

    def _default_exported_move_qty(self):
        return len(self._get_exported_moves())

    def _get_exported_moves(self):
        AccountMove = self.env["account.move"]
        return AccountMove.search(
            [
                ("id", "in", self.env.context.get("active_ids", [])),
                ("account_export_id", "!=", False),
            ]
        )

    def button_unexport(self):
        moves = self._get_exported_moves()
        moves.with_context(ignore_account_move_exported=True).write(
            {"account_export_id": False}
        )
