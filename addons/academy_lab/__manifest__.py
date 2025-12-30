{
    'name': "Academy Lab",
    'author': "Esraa",
    'category': "",
    'version': "18.0.1.0.0",
    'depends': ['base','mail','contacts', 'sale', 'account'],
    'data': [
        'security/academy_security.xml',
        'security/ir.model.access.csv',
        'security/academy_record_rules.xml',

        'views/base_menu.xml',
        'views/course_views.xml',
        'views/category_views.xml',
        'views/enrollment_views.xml',
        'views/res_partner_views.xml',
        'wizard/academy_product_wizard_views.xml',

    ],
    'application': True, 
}