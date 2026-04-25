base_user = env.ref('base.group_user')
g_op = env.ref('cement_production_register.group_cement_operator')
g_cp = env.ref('cement_production_register.group_cement_chef_poste')
g_cs = env.ref('cement_production_register.group_cement_chef_service')
g_cd = env.ref('cement_production_register.group_cement_chef_departement')
g_ad = env.ref('cement_production_register.group_cement_admin')

User = env['res.users']
Employee = env['hr.employee']


def upsert(login, name, groups):
    user = User.search([('login', '=', login)], limit=1)
    if not user:
        user = User.create({
            'login': login,
            'name': name,
            'password': login,
            'groups_id': [(6, 0, [base_user.id] + [g.id for g in groups])],
        })
    else:
        user.write({'groups_id': [(6, 0, [base_user.id] + [g.id for g in groups])]})
    emp = Employee.search([('user_id', '=', user.id)], limit=1)
    if not emp:
        emp = Employee.create({'name': name, 'user_id': user.id})
    return user, emp


upsert('mservice', 'Mme Latifa (Chef Service)', [g_cs])
upsert('mdept', 'M. Hassan (Chef Departement)', [g_cd])

groups = [
    ('A', 'group_a', 'karim', 'Karim (Chef Poste A)'),
    ('B', 'group_b', 'said',  'Said (Chef Poste B)'),
    ('C', 'group_c', 'yass',  'Yassine (Chef Poste C)'),
    ('D', 'group_d', 'nabil', 'Nabil (Chef Poste D)'),
]
for code, xmlid, login, name in groups:
    u, emp = upsert(login, name, [g_cp])
    sg = env.ref('cement_production_register.' + xmlid)
    sg.write({'chef_poste_id': emp.id})

operators = [
    ('group_a', [('ahmed', 'Ahmed'), ('ali', 'Ali')]),
    ('group_b', [('omar',  'Omar'),  ('reda', 'Reda')]),
    ('group_c', [('ismail','Ismail'), ('jamal','Jamal')]),
    ('group_d', [('tarek', 'Tarek'), ('khalid','Khalid')]),
]
for xmlid, ops in operators:
    emp_ids = []
    for login, name in ops:
        u, emp = upsert(login, name, [g_op])
        emp_ids.append(emp.id)
    sg = env.ref('cement_production_register.' + xmlid)
    sg.write({'operator_ids': [(6, 0, emp_ids)]})

env.cr.commit()
print("SEED_OK: 14 users + 14 employees + 4 shift groups assigned")
exit()
