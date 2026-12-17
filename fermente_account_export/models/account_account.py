# Copyright (C) 2015 - Today: GRAP (http://www.grap.coop)
# @author: Julien WESTE
# @author: Sylvain LE GAL (https://twitter.com/legalsylvain)
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl.html).


from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class AccountAccount(models.Model):
    _inherit = "account.account"

    export_suffix_on_tax_required = fields.Boolean(
        string="Export according to Taxes",
        tracking=True,
        help="If checked, when you export moves from this account,"
        " it will create one account for each Tax Code",
    )

    export_suffix_on_tax_default = fields.Char(
        string="Tax Suffix if undefined",
        tracking=True,
        help="When exporting Entries, this suffix will be"
        " appended to the Account Number to make it a new Account,"
        " if 'Export according to Taxes' is checked, and"
        " if no taxes is defined on the account move line.",
    )

    export_code_emulation = fields.Char(compute="_compute_export_code_emulation")

    export_code_emulation_tooltip = fields.Text(
        compute="_compute_export_code_emulation"
    )

    export_code_emulation_error = fields.Char(compute="_compute_export_code_emulation")

    export_add_company_suffix = fields.Boolean(
        string="Add Company Suffix",
        compute="_compute_export_add_company_suffix",
        store=True,
        readonly=False,
        help="When exporting this account, the company code"
        " will be suffixed at the end of the accounting code.",
    )

    export_add_partner_suffix = fields.Boolean(
        string="Add Partner Suffix",
        compute="_compute_export_add_partner_suffix",
        store=True,
        readonly=False,
        help="When exporting this account, the partner code"
        " will be suffixed at the end of the accounting code.",
    )

    @api.depends(
        "account_type",
        "company_id.fiscal_type",
        "company_id.fiscal_company_id.third_account_add_company_suffix",
    )
    def _compute_export_add_company_suffix(self):
        for account in self:
            account.export_add_company_suffix = (
                account.company_id.fiscal_company_id.third_account_add_company_suffix
                and account.company_id.fiscal_type
                in [
                    "fiscal_child",
                    "fiscal_mother",
                ]
                and account.account_type in ["asset_receivable", "liability_payable"]
            )

    @api.depends(
        "account_type", "company_id.fiscal_company_id.third_account_add_partner_suffix"
    )
    def _compute_export_add_partner_suffix(self):
        for account in self:
            account.export_add_partner_suffix = (
                account.company_id.fiscal_company_id.third_account_add_partner_suffix
                and account.account_type
                in [
                    "asset_receivable",
                    "liability_payable",
                ]
            )

    @api.depends(
        "account_type",
        "company_id.fiscal_type",
        "export_suffix_on_tax_required",
        "export_suffix_on_tax_default",
        "export_add_company_suffix",
        "export_add_partner_suffix",
    )
    def _compute_export_code_emulation(self):
        for account in self:
            code, message = account._get_account_code(False)
            account.export_code_emulation = code
            account.export_code_emulation_error = message
            account.export_code_emulation_tooltip = (
                _(
                    "- 'YYY' symbolizes the trigram of the activity that will be added"
                    " at the end of the code of account"
                    " (generally for payable and receivable accounts).\n"
                )
                + _(
                    "- 'AAAA' symbolizes the suffix of the partner that will be added"
                    " at the end of the code of account"
                    " (generally for payable and receivable accounts).\n"
                )
                + _(
                    "- 'T' symbolizes the tax suffix that will be added"
                    " at the end of the code of the Profit & Loss account,"
                    " according to the VAT collected or deducted."
                )
            )

    def _get_account_code(self, line):
        self.ensure_one()
        fiscal_company = self.company_id.fiscal_company_id

        # Base Account Code
        result = self.code

        # Company Suffix
        if (
            fiscal_company.third_account_add_company_suffix
            and self.export_add_company_suffix
        ):
            if not line:
                # For demo display
                result += "YYY"
            else:
                result += line.company_id.code

        # Partner Suffix
        if (
            fiscal_company.third_account_add_partner_suffix
            and self.export_add_partner_suffix
        ):
            if not line:
                # For demo display
                result += "AAAA"
            elif line.partner_id:
                result += line.partner_id.export_suffix

        # Tax Suffix
        if self.export_suffix_on_tax_required:
            if line:
                if line.tax_ids:
                    if line.tax_ids[0].export_suffix:
                        # Tax code is defined
                        result += line.tax_ids[0].export_suffix
                    else:
                        # Incorrect Tax setting
                        raise ValidationError(
                            _(
                                "The account %(account_code)s - %(account_name)s"
                                " is set 'export with tax"
                                " suffix' but no tax suffix is defined for"
                                " the tax %(tax_name)s.\n Move %(move_name)s",
                                account_code=self.code,
                                account_name=self.name,
                                tax_name=line.tax_ids[0].name,
                                move_name=line.move_id.name,
                            )
                        )
                elif self.export_suffix_on_tax_default:
                    # Default Tax Code is defined
                    result += self.export_suffix_on_tax_default
                else:
                    # Incorrect account setting
                    raise ValidationError(
                        _(
                            "The account %(account_code)s - %(account_name)s"
                            " is set 'export with tax"
                            " suffix' but no default code is defined on"
                            " the account.\n Move %(move_name)s",
                            account_code=self.code,
                            account_name=self.name,
                            move_name=line.move_id.name,
                        )
                    )
            else:
                result += "T" * (len(self.export_suffix_on_tax_default or "1"))

        message_error = False
        if (
            fiscal_company.max_size_account_code
            and len(result) > fiscal_company.max_size_account_code
        ):
            message_error = _(
                "Account code '%(account_code)s' is too long to be exported"
                " to the accounting software. The maximum length is %(max_size)s.",
                account_code=result,
                max_size=fiscal_company.max_size_account_code,
            )

            if line:
                raise ValidationError(message_error)

        if line:
            return result

        return result, message_error
