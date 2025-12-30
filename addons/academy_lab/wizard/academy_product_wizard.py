from odoo import models, fields, api

class AcademyProductWizard(models.TransientModel):
    _name = 'academy.product.wizard'
    _description = 'Generate Product from Course'

    name = fields.Char(required=True, string='Product Name')
    price = fields.Float(required=True, string='Price')


    # ِthis method called when user clicks the create button
    # Creates a new service product and links it to the current course.
    def action_create_product(self):

        # Step 1: Get the active course (the course we came from) from active_id in context and then load this course 
        course_id = self.env.context.get('active_id')
        course = self.env['academy.course'].browse(course_id)

        # Step 2: Create a new product.product record with the provided name and price, and link it to the course
        product = self.env['product.product'].create({
            'name': self.name,
            'type': 'service',  # Service product type not stockable
            'list_price': self.price,
            'course_id': course.id,
        })

        # Step 3: Link the product back to the course
        course.write({
            'product_id': product.id
        })

        # Step 4: Close the wizard
        return {
            'type': 'ir.actions.act_window_close'  # Closes the popup
        }

