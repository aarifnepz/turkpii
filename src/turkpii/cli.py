"""Command line interface: ``turkpii`` or ``python -m turkpii``."""

from __future__ import annotations

import argparse
import io
import json
import sys
from typing import List, Optional, Sequence, TextIO

from . import __version__
from .allowlist import Allowlist
from .anonymizer import Anonymizer
from .detectors.names import MissingDependencyError
from .entities import EntityType
from .masking import MaskStyle

EPILOG = """examples:
  echo "Ahmet Yılmaz, TC 10000000146" | turkpii
  turkpii input.txt -o output.txt --style pseudonym
  turkpii input.txt --only TCKN,IBAN --style partial
  turkpii input.txt --detect          # list what was found as JSON
  turkpii input.txt --allow-domain example.edu.tr --phone-kinds mobile
"""


def _type_list(value: str) -> List[str]:
    items = [v for v in (p.strip() for p in value.split(",")) if v]
    for item in items:
        try:
            EntityType.parse(item)
        except ValueError as exc:
            raise argparse.ArgumentTypeError(str(exc)) from None
    return items


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="turkpii",
        description="Find and mask personal data (names, TCKN, phone, e-mail, IBAN) in Turkish text.",
        epilog=EPILOG,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("input", nargs="?", default="-", help="input file (default: stdin)")
    parser.add_argument("-o", "--output", default="-", help="output file (default: stdout)")
    parser.add_argument(
        "-s", "--style", default="tag", choices=[s.value for s in MaskStyle], help="replacement style (default: tag)"
    )
    parser.add_argument("-l", "--labels", default="tr", choices=["tr", "en"], help="placeholder language (default: tr)")
    parser.add_argument(
        "--only", type=_type_list, metavar="TYPES", help="comma separated types to mask, e.g. TCKN,IBAN"
    )
    parser.add_argument("--exclude", type=_type_list, metavar="TYPES", help="comma separated types to leave alone")
    parser.add_argument(
        "-n",
        "--names",
        default="auto",
        choices=["auto", "ner", "gazetteer", "both", "off"],
        help="person name detection (default: auto = NER if installed, else gazetteer)",
    )
    parser.add_argument("--model", default=None, help="Hugging Face model id for --names ner")
    parser.add_argument("--salt", default=None, help="secret key for --style hash (stable hashes across runs)")
    parser.add_argument("--no-validate", action="store_true", help="also mask numbers that fail checksum checks")
    parser.add_argument(
        "--tckn-check",
        choices=["checksum", "lenient", "none"],
        default=None,
        help="how strictly to check TCKNs (default: checksum; lenient = last digit even, catches typos)",
    )
    parser.add_argument(
        "--phone-kinds",
        type=lambda v: [p.strip() for p in v.split(",") if p.strip()],
        metavar="KINDS",
        help="comma separated phone kinds to mask: mobile,landline,special (default: all)",
    )
    parser.add_argument("--allow-email", action="append", default=[], metavar="ADDR", help="never mask this address")
    parser.add_argument(
        "--allow-domain",
        action="append",
        default=[],
        metavar="DOMAIN",
        help="never mask addresses at this domain or its subdomains",
    )
    parser.add_argument("--allow-phone", action="append", default=[], metavar="NUMBER", help="never mask this number")
    parser.add_argument("--json", action="store_true", help="print text, entities and mapping as JSON")
    parser.add_argument("--detect", action="store_true", help="only list the entities found, as JSON")
    parser.add_argument("--encoding", default="utf-8", help="encoding of files and piped text (default: utf-8)")
    parser.add_argument("-V", "--version", action="version", version=f"%(prog)s {__version__}")
    return parser


def _use_encoding(stream: TextIO, encoding: str) -> None:
    """Make a piped or redirected standard stream use ``encoding``.

    Python picks the locale's encoding for pipes, which on Windows is usually
    not UTF-8. ``Yılmaz`` then arrives garbled and is not masked. Terminals
    already handle Unicode, so they are left alone.
    """
    if isinstance(stream, io.TextIOWrapper) and not stream.isatty():
        stream.reconfigure(encoding=encoding, errors="strict")


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        anonymizer = Anonymizer(
            entities=args.only,
            exclude=args.exclude,
            style=args.style,
            labels=args.labels,
            names=args.names,
            ner_model=args.model,
            validate=not args.no_validate,
            tckn_check=args.tckn_check,
            phone_kinds=args.phone_kinds,
            allowlist=Allowlist(emails=args.allow_email, domains=args.allow_domain, phones=args.allow_phone),
            salt=args.salt,
        )
    except (MissingDependencyError, ValueError) as exc:
        parser.error(str(exc))

    try:
        if args.input == "-":
            _use_encoding(sys.stdin, args.encoding)
            text = sys.stdin.read()
        else:
            with open(args.input, encoding=args.encoding) as fh:
                text = fh.read()
    except UnicodeDecodeError:
        parser.error(f"input is not valid {args.encoding}; set the right encoding with --encoding")

    if args.detect:
        output = json.dumps([e.to_dict() for e in anonymizer.detect(text)], ensure_ascii=False, indent=2) + "\n"
    else:
        result = anonymizer.anonymize(text)
        if args.json:
            output = json.dumps(result.to_dict(), ensure_ascii=False, indent=2) + "\n"
        else:
            output = result.text

    if args.output == "-":
        _use_encoding(sys.stdout, args.encoding)
        sys.stdout.write(output)
    else:
        with open(args.output, "w", encoding=args.encoding) as fh:
            fh.write(output)
    return 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
