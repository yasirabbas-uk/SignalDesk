"""Standalone SignalDesk pilot. Supply an authorised test domain with --domain."""
import argparse, datetime, getpass, http.client, json, os, re, sys, uuid, warnings
from pathlib import Path

def parse_domain(value):
    domain = value.strip().lower()
    if len(domain) > 253 or not re.fullmatch(
        r'(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}', domain
    ):
        raise argparse.ArgumentTypeError('Enter a bare test domain without a URL, path or port.')
    return domain
TEST = {'signaldesk_hiring_score': 10, 'signaldesk_eligible_groups': 3,
        'signaldesk_research': 'SignalDesk integration test — fictional data for API validation only.'}
ROOT = Path(os.getenv('LOCALAPPDATA') or Path.home()) / 'SignalDeskPilot'

def require(ok, msg):
    if not ok:
        raise ValueError(msg)

def client(token):
    def call(method, path, body=None):
        conn = http.client.HTTPSConnection('api.attio.com', timeout=20)
        try:
            conn.request(method, '/v2/objects/companies/'+path,
                         None if body is None else json.dumps(body),
                         {'Authorization':'Bearer '+token,'Content-Type':'application/json'})
            response=conn.getresponse()
            require(response.status==200, f'Attio HTTP {response.status}. Check permissions or record in Attio.')
            return json.load(response)['data']
        finally:
            conn.close()
    return call

def lookup(call, domain):
    rows=call('POST','records/query',{'filter':{'domains':{'domain':{'$eq':domain}}},'limit':2})
    require(len(rows)==1,'Expected exactly one company.')
    row=rows[0]
    rid=str(uuid.UUID(row['id']['record_id']))
    values=row['values']
    require([v['domain'].lower() for v in values['domains']]==[domain],'Expected only the test domain.')
    require(values['name'][0]['value'].strip().casefold()=='signaldesk','Expected company name SignalDesk.')
    current={}
    for key in TEST:
        items=values.get(key,[])
        require(isinstance(items,list) and len(items)<=1,'Unexpected attribute format.')
        if items:
            current[key]=items[0]['value']
    other={k:v for k,v in values.items() if k not in TEST}
    return rid,current,other

def run(call, mode, domain, root=ROOT, ask=input):
    attrs={a['api_slug']:a for a in call('GET','attributes')}
    for k,v in TEST.items():
        a=attrs.get(k,{})
        require(a.get('type')==('text' if isinstance(v,str) else 'number')
                and not any(a.get(x) for x in ('is_unique','is_multiselect','is_archived'))
                and (mode=='preview' or a.get('is_writable') is True),'Check attribute '+k)
    before=lookup(call, domain)
    rid,current,other=before
    print('SignalDesk |',domain,'| record ending',rid[-6:])
    for k,v in TEST.items():
        status='empty' if k not in current else 'matches test' if current[k]==v else 'occupied'
        print(k, status, '->', 'empty' if mode=='restore' else v)
    root.mkdir(parents=True,exist_ok=True)
    log=root/'history.jsonl'
    def event(status):
        with log.open('a',encoding='utf8') as f:
            f.write(json.dumps(dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                                    record=rid,mode=mode,status=status))+'\n')
    if mode=='preview':
        print('Read only. No changes.')
        return
    if mode=='write' and current==TEST:
        event('duplicate skipped')
        print('Already up to date. No write sent.')
        return
    if mode=='restore':
        require(current==TEST,'Restore blocked. Values differ from test.')
        events=[json.loads(x) for x in log.read_text(encoding='utf8').splitlines()] if log.exists() else []
        verified=[x for x in events if x['record']==rid and x['status']=='verified']
        require(verified and verified[-1]['mode']=='write','No matching verified local write.')
        payload={k:[] for k in TEST}
        expected={}
    else:
        require(mode=='write' and not current,'Write blocked. All three fields must be empty.')
        payload=TEST
        expected=TEST
    phrase=mode.upper()+' '+domain
    if ask('Type '+phrase+' to proceed, or press Enter to cancel: ')!=phrase:
        print('Cancelled.')
        return
    require(lookup(call, domain)==before,'Record changed during review. Cancelled.')
    event('attempt')
    try:
        result=call('PUT','records/'+rid,{'data':{'values':payload}})
        require(result['id']['record_id']==rid,'Unexpected result ID.')
        rid2,after,rest=lookup(call, domain)
        require(rid2==rid and after==expected,'Read-back failed.')
    except BaseException:
        print('Unverified attempt. Inspect Attio before taking further action. No automatic retries.')
        raise
    event('verified')
    print('PASS: three fields verified by read-back.',log)
    diff=sorted(k for k in set(other)|set(rest) if other.get(k)!=rest.get(k))
    print('Other returned fields with differences:',', '.join(diff) or 'none')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('mode',choices=['preview','write','restore'],nargs='?',default='preview')
    parser.add_argument('--domain', required=True, type=parse_domain,
                        help='Exact domain of the authorised SignalDesk test company')
    args=parser.parse_args()
    mode=args.mode
    if not sys.stdin.isatty():sys.exit('Use an interactive terminal.')
    warnings.simplefilter('error',getpass.GetPassWarning)
    try:
        token=getpass.getpass('Attio token (hidden): ').strip()
        require(re.fullmatch(r'[!-~]+',token),'Invalid token format.')
        run(client(token),mode,args.domain)
    except ValueError as err:
        sys.exit(str(err))
    except (Exception,KeyboardInterrupt):
        sys.exit('Stopped. Check connection, terminal, local history and Attio before retrying.')
