"""Read-only headline replay. No database or network access."""
from discovery81 import RULES, expansion_match, re
EXAMPLES=[
 ('Stripe','Stripe expands in Toronto to accelerate Canadian business growth'),
 ('Cloudflare','Cloudflare Expands EMEA Operations with New Headquarters to Further Support Growing Customer Demand & Innovation')]
if __name__=='__main__':
    import sys
    rows=[tuple(sys.argv[1:])] if len(sys.argv)==3 else EXAMPLES
    for company,headline in rows:
        match=expansion_match(headline,company)
        print(company,headline,sep=' | ')
        print('Expansion match:',match.group() if match else 'none')
    print('Offline replay only. No dates, scores or review records changed.')
