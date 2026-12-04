"""Example client-name rules for tools/excel_to_profit_csv.py (made-up names).

Copy this file to tools/client_aliases.py and put the real names there; that file is in .gitignore.
"""

# Exact row name in the Excel (upper case, accents removed) -> (client, project or None).
# None as the project means "use the service section the row is in".
ALIASES = {
    'ACME HOTEL': ('Acme Hotel', None),
    'HOTEL ACME': ('Acme Hotel', None),
    'WEB ACME HOTEL': ('Acme Hotel', 'Website'),
    'HOSTING ACME HOTEL': ('Acme Hotel', 'Hosting'),
    'ALQUILER OFICINA': ('CuCo (internal)', 'Office rent'),  # the agency's own costs: kept out of client profit
}

# Keyword rules for names not in ALIASES: the first keyword found gives the client and the rest of
# the name becomes the project ("CATALOGO ACME" -> ACME · Catalogo). The converter writes every
# grouping to a review list so the owner can confirm them.
RULES = [
    ('ACME', 'Acme Hotel'),
    ('CUCO', 'CuCo (internal)'),
]

# Words kept in capitals when names are tidied up.
ACRONYMS = {'USA', 'SEO'}
