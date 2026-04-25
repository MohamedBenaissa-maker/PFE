u = env['res.users'].search([('id', 'in', [1, 2])])
for user in u:
    print("ADMIN_INFO id=%s login=%s name=%s email=%s" % (user.id, user.login, user.name, user.email or "(none)"))
exit()
