# @author: Sylvain LE GAL
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl.html).


from odoo import api, fields, models

from . import export_type_format


class ResCompany(models.Model):
    _inherit = "res.company"

    export_type = fields.Selection(
        selection=export_type_format._SELECTION_EXPORT_TYPE, tracking=True
    )

    max_size_account_code = fields.Integer(tracking=True)

    third_account_add_company_suffix = fields.Boolean(
        string="Add Company Suffix",
        tracking=True,
        compute="_compute_third_account_add_company_suffix",
        readonly=False,
        store=True,
    )

    third_account_add_partner_suffix = fields.Boolean(
        string="Add Partner Suffix", default=True, tracking=True
    )

    @api.depends("fiscal_type")
    def _compute_third_account_add_company_suffix(self):
        for company in self:
            company.third_account_add_company_suffix = company.fiscal_type in [
                "fiscal_child",
                "fiscal_mother",
            ]
