"""Mask personal data before an LLM call and restore it in the answer.

The model only ever sees placeholders such as [AD_1] and [TCKN_1]. Keep one
Anonymizer per conversation so the same person keeps the same placeholder.

Run: python examples/llm_roundtrip.py
"""

from turkpii import Anonymizer, deanonymize


def fake_llm(prompt: str) -> str:
    # Stand-in for your real model call (OpenAI, Anthropic, a local model...).
    return "Sayın [AD_1], [TCKN_1] numaralı başvurunuz alınmıştır. Sizi [TELEFON_1] numarasından arayacağız."


conversation = Anonymizer(style="pseudonym")

user_message = "Ben Mehmet Kara, TC 12345678950. Başvurum ne durumda? Tel: 0533 000 00 00"
masked = conversation.anonymize(user_message)
print("Sent to the model:", masked.text)

answer = fake_llm(masked.text)
print("Model answer:     ", answer)
print("Shown to the user:", deanonymize(answer, masked.mapping))
