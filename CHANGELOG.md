# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
[Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added

- The gazetteer uses the words around a name, so it finds names that are not in
  its list: after form labels (`Ad Soyad:`, `Adı:`, `İmza:`), when people
  introduce themselves (`ben ...`, `adım ...`), under `Saygılarımla,` and before
  `adlı öğrenci`. After `Ad Soyad:` it also finds names typed in lowercase.
- An unknown capitalised word before a common surname is a name
  (`Tuvana Korkmaz`). Any surname ending in `-oğlu` counts too.
- More than 560 given names, among them names that are common in the southeast
  (`Rojin`, `Zelal`) and new spellings.

### Fixed

- `12 Eylül`, `Orta Asya` and `Bayram` on their own are no longer masked as
  names.

### Changed

- README: recommends `names="both"` with `turkpii[ner]` when a missed name
  matters more than speed, and explains that `"auto"` uses the model alone.

## [0.1.2] - 2026-12-31

### Added

- More than 650 given names for the gazetteer, among them `Ümit`, `Fırat`,
  `Çiğdem`, `Gönül` and `Yalçın`. Names that are also everyday words (`Güneş`,
  `İnci`) still need a surname or a title next to them.
- The gazetteer finds names, titles and honorifics typed without Turkish letters
  (`Ayse Yilmaz`, `Sayin Ozturk`, `ISMAIL`), and names with a circumflex
  (`Kâzım`).

### Changed

- Common phrases such as `Çağrı Merkezi` and `Güneş Enerjisi` are not taken for a
  given name and a surname.

## [0.1.1] - 2026-12-31

### Fixed

- The command line tool now reads and writes piped text as UTF-8 on every
  system. On Windows it used the system encoding, so names with Turkish letters
  could stay partly visible (`Ahmet Yılmaz` became `[AD] Yılmaz`).
- Names are now masked fully when accented letters are stored as two characters
  (`ş` as `s` plus a separate cedilla), as in text from macOS and some PDFs.
  Before, `Ahmet Şahin` written that way became `[AD] Şahin`.
- `--encoding` now also applies to piped text, and input that does not match the
  encoding is reported as an error.
- README: Python version (3.10+) and links that did not work on PyPI.

## [0.1.0] - 2026-12-31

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
