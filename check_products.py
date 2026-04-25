prods = env['product.product'].search([])
print("=== ALL PRODUCTS (id, name, default_code) ===")
for p in prods:
    print("  id=%d  default_code=%r  name=%r" % (p.id, p.default_code, p.name))
print("\n=== LAST 5 RENASSAGE EVENTS ===")
events = env['cement.event'].search([('event_type', '=', 'renassage')], order='id desc', limit=5)
for e in events:
    bc = (e.product_before.default_code or '') if e.product_before else None
    ac = (e.product_after.default_code or '') if e.product_after else None
    print("  event id=%d  before=%r(code=%r)  after=%r(code=%r)" %
          (e.id, e.product_before.name if e.product_before else None, bc,
           e.product_after.name if e.product_after else None, ac))
exit()
