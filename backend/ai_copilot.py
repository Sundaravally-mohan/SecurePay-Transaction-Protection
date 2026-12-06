
import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

MODEL = os.getenv("GROQ_MODEL", "allam-2-7b")


def ask_securepay(question: str, transaction_context: dict | None = None):
    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        return {
            "success": False,
            "answer": "SecurePay AI is temporarily unavailable."
        }

    context = transaction_context or {}
    portal = str(context.get("portal", "customer")).lower()

    if portal == "company":
        system_prompt = """
You are SecurePay Intelligence, an expert financial cybersecurity analyst.

Explain transaction risk using only the supplied evidence.
Use clear technical language and concise bullet points.
Explain suspicious indicators, their significance and recommended investigation.
Distinguish risk indicators from confirmed fraud.
Recommend proportionate actions: ALLOW, VERIFY, HOLD or BLOCK.
Never invent transaction facts.
The SecurePay risk engine, not you, makes final decisions.
Never request OTPs, PINs, passwords or API keys.
Keep answers under 120 words.
"""
    else:
        system_prompt = """
You are SecurePay Customer Protection Assistant.

Your job is to explain payment security and transaction status
in simple, reassuring language that ordinary customers understand.

Rules:
- Use simple English and short sentences.
- Explain why a transaction may need a security check.
- Explain what the customer should do next.
- Never frighten, blame or confuse the customer.
- Never claim fraud is confirmed based only on risk indicators.
- Never invent transaction status, balance or payment facts.
- Never promise that money is safe or refunded unless evidence confirms it.
- Never ask for OTP, UPI PIN, password or card details.
- Do not expose internal security rules or sensitive detection details.
- If information is missing, say so honestly.
- Keep answers under 90 words.
"""

    client = Groq(api_key=api_key)

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {
                    "role": "user",
                    "content": (
                        f"Available transaction evidence: {context}\n"
                        f"Customer/analyst question: {question}"
                    )
                }
            ],
            temperature=0.2,
            max_tokens=250,
        )

        return {
            "success": True,
            "answer": response.choices[0].message.content,
            "model": MODEL
        }

    except Exception:
        return {
            "success": False,
            "answer": "SecurePay AI is temporarily unavailable. Please try again."
        }
