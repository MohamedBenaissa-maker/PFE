for uid, label in [(1, 'admin'), (7, 'mservice'), (9, 'karim'), (13, 'ahmed')]:
    Menu = env['ir.ui.menu'].sudo(uid)
    root = env.ref('cement_production_register.menu_cement_root').sudo(uid)
    visible = Menu.search([('id', 'child_of', root.id)])
    names = [m.complete_name for m in visible]
    print("=== %s (uid=%d) sees %d menus ===" % (label, uid, len(visible)))
    for n in names:
        print("   " + n)
exit()
