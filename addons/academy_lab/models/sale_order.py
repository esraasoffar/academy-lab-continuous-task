from odoo import models

class SaleOrder(models.Model):
    _inherit = 'sale.order'

    def action_confirm(self):
        # Override the action_confirm method to add custom behavior
        result = super(SaleOrder, self).action_confirm()

        for order_line in self.order_line:
            product = order_line.product_id
            course = product.product_tmpl_id.course_id

            if course:
                student = self.partner_id
                
                # STEP 5: Check if enrollment already exists (prevent duplicates)
                existing_enrollment = self.env['academy.enrollment'].search([
                    ('student_id', '=', student.id),
                    ('course_id', '=', course.id),
                ], limit=1)

                if existing_enrollment:
                    continue
                else:
                    self.env['academy.enrollment'].create({
                        'student_id': student.id,
                        'course_id': course.id,
                        'state': 'draft',
                    })
        return result

