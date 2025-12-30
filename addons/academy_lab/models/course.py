from odoo import api, models, fields
from odoo.exceptions import ValidationError

class Course(models.Model):
    _name = "academy.course"
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(required=True, tracking=True)
    code = fields.Char(required=True, index=True) #uppercase conts
    description = fields.Text()
    instructor_id = fields.Many2one(
        'res.partner', string="Instructor"
    )
    category_id = fields.Many2one('academy.course.category')
    duration_hours = fields.Float()
    max_students = fields.Integer(default=20)
    state = fields.Selection(
        [
            ('draft', 'Draft'),
            ('published', 'Published'),
            ('in_progress', 'In Progress'),
            ('done', 'Done'),
            ('cancelled', 'Cancelled'),
        ],
        default='draft',
        tracking=True,
    )
    start_date = fields.Date(tracking=True)
    end_date = fields.Date(tracking=True)
    enrollment_ids = fields.One2many('academy.enrollment', 'course_id', string='Enrollments')
    product_id = fields.Many2one('product.product', string='Related Product', readonly=True)

    
    #computed fields
    enrolled_count = fields.Integer(compute='_compute_enrolled_count', store=True) 
    available_seats = fields.Integer(compute='_compute_available_seats', store=True)
    is_full = fields.Boolean(compute='_compute_is_full', store=True)
    sale_order_count = fields.Integer(string='Sale Orders', compute='_compute_sale_order_count')
    
    #related fields
    instructor_name = fields.Char(related='instructor_id.name',string="Instructor name", store=True)


    @api.depends('product_id')
    def _compute_sale_order_count(self):
        for course in self:
            if course.product_id:
                order_lines = self.env['sale.order.line'].search([
                    ('product_id', '=', course.product_id.id),
                    ('order_id.state', 'in', ['sale', 'done'])
                ])
                course.sale_order_count = len(order_lines.mapped('order_id'))





    @api.depends('enrollment_ids.state')
    def _compute_enrolled_count(self):
        for rec in self:
            rec.enrolled_count = len(rec.enrollment_ids.filtered(lambda e: e.state == 'confirmed'))
            print("Enrolled count computed:", rec.enrolled_count)

    @api.depends('max_students', 'enrollment_ids.state')
    def _compute_available_seats(self):
        for rec in self:
            print("Computing available seats for course:", rec.available_seats)
            confirmed_enrollments = len(rec.enrollment_ids.filtered(lambda e: e.state == 'confirmed'))
            rec.available_seats = rec.max_students - confirmed_enrollments

    @api.depends('available_seats')
    def _compute_is_full(self):
        for rec in self:
            rec.is_full = (rec.available_seats <= 0)        

    @api.constrains('code')
    def _check_uppercase(self):
        for rec in self:
            if rec.code and not rec.code.isupper():
                raise ValidationError("Code must be uppercase")


    @api.constrains('start_date', 'end_date')
    def _check_dates(self):
        for rec in self:
            if rec.start_date and rec.end_date and rec.start_date > rec.end_date:
                raise ValidationError("Start date must be before end date")

    @api.constrains('max_students')
    def _check_max_students(self):
        for rec in self:
            if rec.max_students <= 0 :
                raise ValidationError("Max Students must be greater than 0")

    #auto convert the code to uppercase
    @api.onchange('code')
    def _onchange_code_uppercase(self):
        if self.code:
            self.code = self.code.upper()

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('code'):
                vals['code'] = vals['code'].upper()
        return super().create(vals_list)   

    
    #sql constraints
    _sql_constraints = [
        ("unique_code", "unique(code)", "Code must be unique!"),
    ]


    def write(self, vals):
        if vals.get('code'):
            vals['code'] = vals['code'].upper()
        return super().write(vals)    


    def action_publish(self):
        for rec in self:
            if rec.state == 'draft':
                rec.state = 'published'
            else:
                raise ValidationError("Only draft courses can be published.")

    def action_start(self):
        for rec in self:
            if rec.state == 'published':
                rec.state = 'in_progress'
            else:
                raise ValidationError("Only published courses can be started.")

    def action_complete(self):
        for rec in self:
            if rec.state == 'in_progress':
                rec.state = 'done'
            else:
                raise ValidationError("Only in-progress courses can be completed.")                

    def action_cancel(self):
        for rec in self:
            if rec.state in ['in_progress','done','cancelled']:
                raise ValidationError("In-progress courses cannot be cancelled.")
            rec.state = 'cancelled'


    def action_show_enrollments(self):
    # return an action or wizard
        return {
            'name': 'Enrollments',
            'type': 'ir.actions.act_window',
            'res_model': 'academy.enrollment',
            'view_mode': 'list,form',
            'domain': [('course_id','=', self.id)],
            'context': {
                'default_course_id': self.id,
                'create': True,
                },
        }


    def action_open_product_wizard(self):
        """
        Opens the product generation wizard with course name pre-filled.
        This method is called when 'Generate Product' button is clicked.
        """
        return {
            'type': 'ir.actions.act_window',  # Opens a window
            'name': 'Generate Product',        # Window title
            'res_model': 'academy.product.wizard',  # model to open
            'view_mode': 'form',               # Show as a form
            'target': 'new',                   # Open as popup
            'context': {
                'default_name': self.name,     # Pre-fill name with course name
            }
        }
    
    # Smart button action to view related sales orders
    def action_view_sales(self):
        self.ensure_one()

        # Find all sale order lines containing this course's product
        order_lines = self.env['sale.order.line'].search([
            ('product_id', '=', self.product_id.id)
        ])
        
        # Get the sale order IDs
        sale_order_ids = order_lines.mapped('order_id').ids
        
        return {
            'type': 'ir.actions.act_window',
            'name': 'Sales Orders',
            'res_model': 'sale.order',
            'view_mode': 'list,form',
            'domain': [('id', 'in', sale_order_ids)],
            'context': {'default_product_id': self.product_id.id}
        }


