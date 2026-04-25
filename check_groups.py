groups = [
    'group_cement_operator',
    'group_cement_chef_poste',
    'group_cement_chef_service',
    'group_cement_chef_departement',
    'group_cement_admin',
]
print("=== GROUP IMPLIED_IDS CHAIN ===")
for xmlid in groups:
    g = env.ref('cement_production_register.' + xmlid)
    implied = ", ".join(g.implied_ids.mapped('name')) or "(none)"
    print("  %s (id=%d) -> implied: %s" % (xmlid, g.id, implied))

print("\n=== USER GROUP MEMBERSHIP ===")
logins = ['mohamedbenaissa735@gmail.com', 'mservice', 'mdept', 'karim', 'ahmed']
for login in logins:
    u = env['res.users'].search([('login', '=', login)], limit=1)
    if not u:
        print("  %s: NOT FOUND" % login)
        continue
    cement_groups = [g.name for g in u.groups_id if 'Cim' in (g.category_id.name or '') or 'Manufacturing' in (g.category_id.name or '') or g.name in ('Opérateur', 'Chef de Poste', 'Chef de Service', 'Chef de Département', 'Administrateur Cimenterie')]
    print("  %s (id=%d): %s" % (login, u.id, ", ".join(cement_groups) or "(no cimenterie groups)"))

exit()
