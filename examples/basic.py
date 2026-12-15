"""Basic usage. Run: python examples/basic.py"""

from turkpii import Anonymizer, anonymize, detect

TEXT = (
    "Merhaba, ben Ayşe Demir. TC kimlik numaram 10000000146, telefonum 0532 000 00 00, "
    "e-postam ayse.demir@example.com ve IBAN'ım TR05 0009 9000 0000 0000 0000 01."
)

print(anonymize(TEXT))

for style in ("pseudonym", "hash", "redact", "partial"):
    print(f"{style:>9}: {Anonymizer(style=style, salt='demo').anonymize(TEXT).text}")

print("\nFound:")
for entity in detect(TEXT):
    print(f"  {entity.type.value:<7} {entity.start:>3}-{entity.end:<3} {entity.text}")
