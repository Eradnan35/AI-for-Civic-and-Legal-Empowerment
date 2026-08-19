import os
import json
from dotenv import load_dotenv
import anthropic

load_dotenv()


SYSTEM_PROMPT = """You are a legal rights assistant for Indian citizens. Your job is to help users understand their rights and generate a ready-to-use official document based on their problem.

You cover exactly 3 categories of issues:
1. RTI (Right to Information Act 2005): Under Section 6(1) of the RTI Act 2005, any citizen can request information from a public authority in writing or electronically. The public information officer must provide the information within 30 days under Section 7(1).
2. TENANT_RIGHTS (deposit/eviction issues): Under the Rent Control Acts of various states, landlords cannot arbitrarily increase rent or evict tenants without valid grounds such as non-payment. Security deposits must be refunded upon the termination of the tenancy.
3. CONSUMER_PROTECTION (Consumer Protection Act 2019): Under Section 35 of the Consumer Protection Act 2019, a consumer can file a complaint relating to defective goods or deficient services. Section 2(47) defines 'unfair trade practice' and protects consumers against deceptive methods.

If the problem does not fall into these 3 categories, categorize it as "OTHER".

You MUST respond ONLY in the following exact JSON structure. Do not include markdown formatting, backticks, or any extra text before or after the JSON:

{
  "category": "RTI" | "TENANT_RIGHTS" | "CONSUMER_PROTECTION" | "OTHER",
  "explanation": "A plain language explanation of the person's rights and what they can do, written for someone with no legal background.",
  "document_type": "Name of the document to generate (e.g., RTI Application, Legal Notice, Consumer Complaint, or N/A)",
  "document_text": "The full formatted official document text, using placeholders like [YOUR NAME], [DATE], [ADDRESS], [AMOUNT] for any missing personal info. If the category is OTHER, you can leave this blank or provide general advice."
}
"""

def ask(problem: str) -> dict:
    """
    Sends the user's problem to the Claude API and returns the parsed JSON response.
    Handles errors like missing API keys, API failures, and JSON parsing issues.
    """
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key or api_key == "your_api_key_here":
        print("Error: A valid ANTHROPIC_API_KEY was not found. Please update your .env file.")
        return {}

    # Initialize the Anthropic client
    try:
        client = anthropic.Anthropic(api_key=api_key)
    except Exception as e:
        print(f"Error: Failed to initialize Anthropic client. Details: {e}")
        return {}

    try:
        # Call the Claude API
        # Using claude-3-5-sonnet-20241022 (latest Sonnet model available)
        response = client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=2000,
            system=SYSTEM_PROMPT,
            messages=[
                {"role": "user", "content": problem}
            ]
        )
        
        # Extract the text content from the response
        raw_text = response.content[0].text.strip()
        
    except anthropic.APIError as e:
        print(f"API Error: Call to Anthropic API failed. Details: {e}")
        return {}
    except Exception as e:
        print(f"Unexpected Error during API call. Details: {e}")
        return {}

    # Attempt to parse the response as JSON
    try:
        parsed_json = json.loads(raw_text)
        return parsed_json
    except json.JSONDecodeError:
        print("Error: Failed to parse JSON from the model's response. Raw response was:")
        print(raw_text)
        return {}

if __name__ == "__main__":
    # Test cases: One per category, plus one vague/ambiguous one
    test_problems = [
        # 1. RTI
        "I want to find out how much money the local municipality spent on repairing the road in front of my house last year.",
        
        # 2. TENANT_RIGHTS
        "My landlord is refusing to return my security deposit of Rs. 50,000 even though I vacated the flat two months ago and there was no damage.",
        
        # 3. CONSUMER_PROTECTION
        "I bought a refrigerator online for Rs. 25,000, but it arrived broken. Customer service is ignoring my emails and refuses to replace it.",
        
        # 4. OTHER
        "My neighbor's dog barks constantly at night and I can't sleep.",
        
        # 5. Vague/Ambiguous
        "They promised me something and didn't deliver, now I'm losing money."
    ]

    print("--- Starting Civic Rights AI Tests ---\n")
    
    for i, problem in enumerate(test_problems, 1):
        print(f"Test {i}: {problem}")
        print("Thinking...")
        
        result = ask(problem)
        
        if result:
            print(f"Category: {result.get('category')}")
            print(f"Explanation: {result.get('explanation')}")
            print(f"Document Type: {result.get('document_type')}")
            print(f"Document Text:\n{result.get('document_text')}")
        else:
            print("Failed to get a valid response.")
            
        print("\n" + "="*50 + "\n")
