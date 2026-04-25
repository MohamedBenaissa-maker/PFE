menu_xmlids = [
    'menu_cement_root',
    'menu_cement_registers', 'menu_cement_register_new', 'menu_cement_register_today', 'menu_cement_register_all',
    'menu_cement_dashboard',
    'menu_cement_reports', 'menu_cement_daily_report', 'menu_cement_report_wizard',
    'menu_cement_planning', 'menu_cement_shift_group', 'menu_cement_shift_rotation', 'menu_cement_shift_rotation_wizard',
    'menu_cement_analytics', 'menu_cement_kpi_equipment', 'menu_cement_events',
    'menu_cement_config', 'menu_cement_line', 'menu_cement_zone', 'menu_cement_equipment', 'menu_cement_silo', 'menu_cement_incident_type',
]
print("=== MENU EXISTENCE ===")
missing = []
for xid in menu_xmlids:
    try:
        m = env.ref('cement_production_register.' + xid)
        groups_str = ", ".join(m.groups_id.mapped('name')) or "(all)"
        action = m.action.id if m.action else None
        print("  OK %s action=%s groups=%s" % (xid, action, groups_str))
    except Exception as e:
        print("  MISSING %s: %s" % (xid, e))
        missing.append(xid)

print("\n=== ACTION EXISTENCE ===")
action_xmlids = [
    'action_cement_register_form', 'action_cement_register_today', 'action_cement_register_list',
    'action_cement_kpi_dashboard',
    'action_cement_daily_report', 'action_report_daily_wizard',
    'action_cement_shift_group', 'action_cement_shift_rotation', 'action_shift_rotation_wizard',
    'action_cement_kpi_equipment', 'action_cement_event',
    'action_cement_line', 'action_cement_zone', 'action_cement_equipment', 'action_cement_silo', 'action_cement_incident_type',
]
for xid in action_xmlids:
    try:
        a = env.ref('cement_production_register.' + xid)
        print("  OK %s id=%d" % (xid, a.id))
    except Exception as e:
        print("  MISSING %s: %s" % (xid, e))

exit()
