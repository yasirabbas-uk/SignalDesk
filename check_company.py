"""Interactive read-only lookup. No record values printed."""
import getpass
import re
import sys
import warnings
import signaldesk_v7 as app

def main():
    if not sys.stdin.isatty():
        raise SystemExit('Open an interactive terminal.')
    domain=input('Existing test company domain (without https://): ').strip().lower()
    if len(domain)>253 or not re.fullmatch(r'(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}',domain):
        raise SystemExit('Invalid domain.')
    warnings.simplefilter('error',getpass.GetPassWarning)
    try:
        app.WRITE=False
        app.ACCESS=getpass.getpass('Attio token (hidden): ').strip()
        if not re.fullmatch(r'[!-~]+',app.ACCESS):
            raise SystemExit('Invalid token format.')
        _,_,fields=app.match6(domain)
        print('PASS: one exact domain match and three compatible attributes.')
        for slug in app.FIELDS:
            print(slug,'populated' if slug in fields else 'empty')
    except getpass.GetPassWarning:
        raise SystemExit('Hidden input unavailable. Use an interactive terminal.')
    except ValueError as error:
        raise SystemExit(str(error))
    except (OSError,app.HTTPException,KeyError,IndexError,TypeError,AttributeError):
        raise SystemExit('Could not verify company. Check the network and API response.')
    finally:
        app.ACCESS=''

if __name__=='__main__':
    main()
