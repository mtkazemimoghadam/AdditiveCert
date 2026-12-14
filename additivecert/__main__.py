import argparse, json, sys
from pathlib import Path
from .certificate import make_certificate, verify_certificate


def load(path):
    if Path(path).stat().st_size>16_000_000:
        raise ValueError('JSON input exceeds 16 MB')
    return json.loads(Path(path).read_text(encoding='utf-8'))


def main(argv=None):
    p=argparse.ArgumentParser(description='Exact finite additive combinatorics certificates')
    sub=p.add_subparsers(dest='cmd',required=True)
    a=sub.add_parser('analyze'); a.add_argument('input'); a.add_argument('-o','--output')
    a.add_argument('--method',choices=['auto','sparse','walsh'],default='auto')
    v=sub.add_parser('verify'); v.add_argument('certificate'); v.add_argument('--method',choices=['auto','sparse','walsh'],default='auto')
    args=p.parse_args(argv)
    try:
        data=load(args.input if args.cmd=='analyze' else args.certificate)
        if args.cmd=='verify':
            ok=verify_certificate(data,args.method); print('VALID' if ok else 'INVALID'); return 0 if ok else 1
        cert=make_certificate(data['dimension'],data['A'],data.get('B'),data.get('generators'),data.get('rank'),args.method)
        text=json.dumps(cert,indent=2,sort_keys=True)+'\n'
        if args.output: Path(args.output).write_text(text,encoding='utf-8')
        else: print(text,end='')
        return 0
    except (OSError,ValueError,KeyError,TypeError) as e:
        print(f'error: {e}',file=sys.stderr); return 2

if __name__=='__main__': sys.exit(main())
