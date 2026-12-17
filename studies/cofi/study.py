"""Headed study commands, launched by the shared desk."""
import argparse

import upstream


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('action',choices=['verify','audit','prepare'])
    parser.add_argument('--registration',type=str)
    parser.add_argument('--destination',type=str)
    args = parser.parse_args()
    if args.action=='verify':
        upstream.verify()
    elif args.action=='prepare':
        import checkpoints
        upstream.verify()
        checkpoints.verify(download=True)
    elif args.action=='audit':
        import drawings
        drawings.run(args.registration,args.destination)


if __name__=='__main__':
    main()
