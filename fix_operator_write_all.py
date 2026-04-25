acls = [
    'access_cement_event_operator',
    'access_cement_production_entry_operator',
    'access_cement_stock_entry_operator',
]
for xid in acls:
    a = env.ref('cement_production_register.' + xid)
    a.write({'perm_write': True})
    print("FIXED %s id=%d" % (xid, a.id))
env['ir.model.access'].call_cache_clearing_methods()
env.cr.commit()
print("ALL_OK")
exit()
