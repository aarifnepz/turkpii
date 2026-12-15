# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
[Semantic Versioning](https://semver.org/).

## [Unreleased]

## [0.1.0] - 2026-12-15

### Added

- Detectors for person names, T.C. Kimlik numbers (checksum validated), Turkish
  phone numbers (mobile, landline, 850, 800), e-mail addresses and TR IBANs
  (mod-97 validated).
- Name detection with a Turkish NER model (`turkpii[ner]`) or a dependency-free
  gazetteer with title, honorific and apostrophe-suffix rules.
- Mask styles: `tag`, `pseudonym`, `hash`, `redact`, `partial`, or a callable.
- Turkish and English placeholder labels, custom labels.
- `deanonymize()` to restore values from a pseudonym or hash mapping.
- Standalone validators: `is_valid_tckn`, `is_valid_tr_iban`, `is_valid_iban`,
  `is_valid_tr_phone`.
- `Allowlist` for public contact details (e-mails, whole domains, phones in
  any format, other exact values) that should never be masked.
- `tckn_check="lenient"` (first digit not 0, last digit even) to also mask
  mistyped TCKNs, and `phone_kinds` to mask only mobile numbers, for example.
- `turkpii` command line tool, with `--allow-*`, `--phone-kinds` and
  `--tckn-check` options.
