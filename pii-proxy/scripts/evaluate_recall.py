import asyncio
import httpx
import re
from app.services.pii_handler import PIIHandler

# Sample prompts with known PII
sample_prompts = [
    "My name is John Doe and I live in New York.",
    "Contact me at john@example.com for more details.",
    "My phone number is 123-456-7890, call me anytime.",
    "I am Alice Smith, born on 01/01/1990.",
    "Send the package to Bob Johnson at 123 Main St, Anytown.",
    "My SSN is 123-45-6789, please verify.",
    "Email me at mary@test.com or call 987-654-3210.",
    "This is David Lee, employee ID 12345.",
    "My full name is Emily Davis and I work at Microsoft.",
    "Reach out to chris@company.org for support.",
    "My contact info: phone 555-123-4567, email tom@domain.com.",
    "I am Sarah Wilson, date of birth 05/15/1985.",
    "Address: 456 Oak Ave, Springfield, for Mike Brown.",
    "SSN: 987-65-4321, name: Lisa Garcia.",
    "Contact: paul@webmail.net, 444-555-6666.",
    "Employee: Nancy Taylor, ID 67890.",
    "Name: Kevin White, email kevin@service.com.",
    "Phone: 777-888-9999, name: Rachel Adams.",
    "DOB: 12/25/1975, SSN: 111-22-3333, name: Steve Miller.",
    "Email: jessica@online.org, address: 789 Pine St, name: Jessica Moore."
]

async def evaluate():
    handler = PIIHandler()
    leakage_count = 0
    restoration_failures = 0
    total = len(sample_prompts)

    async with httpx.AsyncClient() as client:
        for i, prompt in enumerate(sample_prompts, 1):
            try:
                response = await client.post(
                    "http://localhost:8000/pii/v1/proxy/chat",
                    json={"text": prompt, "model": "llama3"},
                    timeout=30.0
                )
                response.raise_for_status()
                data = response.json()

                redacted = data.get("redacted_prompt", "")
                final_response = data.get("response", "")

                print(f"Prompt {i}: {prompt}")
                print(f"Redacted: {redacted}")
                print(f"Response: {final_response}")

                # Check for leakage: detect PII in redacted prompt
                entities_in_redacted = handler.detect_pii(redacted)
                if entities_in_redacted:
                    leakage_count += 1
                    print("⚠️  LEAKAGE DETECTED: PII found in redacted prompt")
                else:
                    print("✅ No leakage detected")

                # Check for restoration success: look for remaining placeholders
                if re.search(r'\[.*?\]', final_response):
                    restoration_failures += 1
                    print("❌ RESTORATION FAILED: Placeholders found in response")
                else:
                    print("✅ Restoration successful")

                print("-" * 50)

            except Exception as e:
                print(f"Error processing prompt {i}: {e}")
                leakage_count += 1  # Count as leakage if error
                restoration_failures += 1
                print("-" * 50)

    leakage_rate = leakage_count / total
    restoration_success_rate = (total - restoration_failures) / total

    print("
📊 EVALUATION RESULTS:"    print(".2%"    print(".2%"    print(f"Total prompts tested: {total}")

if __name__ == "__main__":
    asyncio.run(evaluate())