from odoo.tests.common import tagged

from odoo.addons.account.tests.common import AccountTestInvoicingCommon


@tagged("post_install", "-at_install")
class TestModule(AccountTestInvoicingCommon):
    @classmethod
    def setUpClass(cls, chart_template_ref=None):
        super().setUpClass(chart_template_ref)
        cls.purchase_journal = cls.env["account.journal"].search(
            [
                ("company_id", "=", cls.company_data["company"].id),
                ("type", "=", "purchase"),
            ],
            limit=1,
        )
        cls.purchase_journal.new_move_to_check = True
        cls.accountant_group = cls.env.ref("account.group_account_manager")

    def test_create_move_accountant(self):
        self.env.user.groups_id |= self.accountant_group
        out_invoice = self._create_invoice(move_type="out_invoice")
        self.assertFalse(out_invoice.to_check)
        in_invoice = self._create_invoice(move_type="in_invoice")
        self.assertFalse(in_invoice.to_check)

    def test_create_move_non_accountant(self):
        self.env.user.groups_id -= self.accountant_group
        out_invoice = self._create_invoice(move_type="out_invoice")
        self.assertFalse(out_invoice.to_check)
        in_invoice = self._create_invoice(move_type="in_invoice")
        self.assertTrue(in_invoice.to_check)
