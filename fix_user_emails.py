logins = [
    'mservice', 'mdept',
    'karim', 'said', 'yass', 'nabil',
    'ahmed', 'ali', 'omar', 'reda',
    'ismail', 'jamal', 'tarek', 'khalid',
]
count = 0
for login in logins:
    u = env['res.users'].search([('login', '=', login)], limit=1)
    if not u:
        continue
    vals = {}
    if not u.email:
        vals['email'] = '%s@cimenterie.local' % login
    if 'notification_type' in u._fields and u.notification_type != 'inbox':
        vals['notification_type'] = 'inbox'
    if vals:
        u.write(vals)
        count += 1
        print("FIXED %s: %s" % (login, vals))
env.cr.commit()
print("FIX_OK: updated %d users" % count)
exit()
