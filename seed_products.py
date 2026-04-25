Product = env['product.product']

p1 = Product.search([('name', '=', 'CEM I 42.5 N')], limit=1)
if p1:
    p1.write({'default_code': 'CEM-I-42.5N'})
    print("UPDATE id=%d default_code=CEM-I-42.5N" % p1.id)

p2 = Product.search([('name', '=', 'CEM II 42.5 N')], limit=1)
if p2:
    p2.write({'default_code': 'CEM-II-42.5N'})
    print("UPDATE id=%d default_code=CEM-II-42.5N" % p2.id)

specs = [
    ('CEM I 52.5 R',  'CEM-I-52.5R'),
    ('CEM II 52.5 R', 'CEM-II-52.5R'),
]
for name, code in specs:
    existing = Product.search([('name', '=', name)], limit=1)
    if existing:
        existing.write({'default_code': code})
        print("UPDATE id=%d %s -> %s" % (existing.id, name, code))
    else:
        new = Product.create({'name': name, 'default_code': code, 'type': 'product'})
        print("CREATE id=%d %s (%s)" % (new.id, name, code))

env.cr.commit()
print("PRODUCTS_OK")
exit()
