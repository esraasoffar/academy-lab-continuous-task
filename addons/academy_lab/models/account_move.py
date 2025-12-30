from odoo import models, fields

class AccountMove(models.Model):
    _inherit = 'account.move'

    def action_post(self):
        result = super(AccountMove, self).action_post()

        # loop through each invoice being posted
        for invoice in self:
            if invoice.move_type == 'out_invoice':  # only for customer invoices
                for line in invoice.invoice_line_ids:
                    if line.product_id and line.product_id.course_id:
                        course = line.product_id.course_id
                        student = invoice.partner_id

                        enrollment = self.env['academy.enrollment'].search([
                            ('student_id', '=', student.id),
                            ('course_id', '=', course.id),
                        ], limit=1)

                        if enrollment:
                            enrollment.write({
                                'state': 'confirmed',
                                'invoice_id': invoice.id,
                            })
        return result