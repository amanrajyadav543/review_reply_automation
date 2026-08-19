
import os

from dotenv import load_dotenv
# from huggingface_hub import InferenceClient
from openai import OpenAI

# ============================================================
# Load environment variables
# ============================================================

load_dotenv()


# ============================================================
# Hugging Face configuration
# ============================================================

# HF_TOKEN = os.getenv("HF_TOKEN")

# HF_MODEL = os.getenv(
#     "HF_MODEL",
#     "meta-llama/Llama-3.1-8B-Instruct",
# )

SUPPORT_EMAIL = "support.justcricket@gmail.com"


# if not HF_TOKEN:
#     raise RuntimeError(
#         "HF_TOKEN is not configured"
#     )


# ============================================================
# Hugging Face client
# ============================================================

# client = InferenceClient(
#     provider="auto",
#     api_key=HF_TOKEN,
# )

LOCAL_LLM_URL = "http://127.0.0.1:8080/v1"

LOCAL_LLM_MODEL = (
    "Qwen/Qwen2.5-3B-Instruct-GGUF:Q4_K_M"
)

client = OpenAI(
    base_url=LOCAL_LLM_URL,
    api_key="not-needed",
)
def generate_review_reply(
    review_text: str,
    rating: int,
    author_name: str,
    app_version: str | None = None,
) -> str:

    # --------------------------------------------------------
    # Validate rating
    # --------------------------------------------------------

    if rating < 1 or rating > 5:
        raise ValueError(
            "Rating must be between 1 and 5"
        )


    # --------------------------------------------------------
    # Clean author name
    # --------------------------------------------------------

    author_name = (
        author_name.strip()
        if author_name
        else "there"
    )


    # --------------------------------------------------------
    # Determine rating category
    # --------------------------------------------------------

    if rating >= 4:

        rating_type = "positive"

    elif rating == 3:

        rating_type = "neutral"

    else:

        rating_type = "negative"


    # --------------------------------------------------------
    # System prompt
    #
    # IMPORTANT:
    # Name, email and emoji are handled by Python.
    # We don't ask the LLM to generate them.
    # --------------------------------------------------------

    system_prompt = f"""
You are a professional customer support representative
for a cricket live-score application called Just Cricket.

Generate the MAIN MESSAGE of a Google Play Store review
response.

The review rating category is: {rating_type}

GENERAL RULES:

1. Be polite.
2. Be warm and professional.
3. Sound natural and human.
4. Do not sound like a bot.
5. Do not mention AI.
6. Never argue with the customer.
7. Never make promises that cannot be guaranteed.
8. Do not mention the reviewer's name.
9. Do not mention any email address.
10. Do not use emojis.
11. Do not use quotation marks.
12. Do not repeat the entire review.
13. Keep the generated message short.
14. Keep it under 30 words.
15. Generate ONLY the main message.

FOR POSITIVE REVIEWS:

Thank the user for enjoying the app
and show genuine appreciation.

FOR 3-STAR REVIEWS:

Thank the user for their feedback
and acknowledge that there is room
for improvement.

FOR 1-2 STAR REVIEWS:

Apologize appropriately for their experience
and acknowledge their concerns.

The final response will be formatted by Python,
so do not add the name, email address or emoji.

Generate ONLY the main message.
"""


    # --------------------------------------------------------
    # User prompt
    # --------------------------------------------------------

    user_prompt = f"""
App version: {app_version or "Unknown"}

Rating: {rating}/5

Review:
{review_text}
"""


    # --------------------------------------------------------
    # Call Hugging Face
    # --------------------------------------------------------

    response = client.chat.completions.create(
        model=LOCAL_LLM_MODEL,
        messages=[
            {
                "role": "system",
                "content": system_prompt,
            },
            {
                "role": "user",
                "content": user_prompt,
            },
        ],
        max_tokens=40,
        temperature=0.5,
    )


    # --------------------------------------------------------
    # Extract AI response
    # --------------------------------------------------------

    ai_message = (
        response
        .choices[0]
        .message
        .content
        .strip()
    )


    # --------------------------------------------------------
    # Remove accidental quotation marks
    # --------------------------------------------------------

    ai_message = ai_message.strip(
        '"'
    ).strip(
        "'"
    )


    # --------------------------------------------------------
    # Build final response
    #
    # Python guarantees:
    #
    # 4-5 stars:
    #   - Name
    #   - ❤️
    #   - Email
    #   - Improve app message
    #
    # 3 stars:
    #   - Name
    #   - Email
    #   - Feedback message
    #
    # 1-2 stars:
    #   - Name
    #   - Email
    #   - Support message
    # --------------------------------------------------------

    if rating >= 4:

        final_reply = (
            f"Hi {author_name}, ❤️ "
            f"{ai_message} "
            f"Your support means a lot! "
            f"Share your feedback at "
            f"{SUPPORT_EMAIL} "
            f"and help us make Just Cricket "
            f"even better."
        )


    elif rating == 3:

        final_reply = (
            f"Hi {author_name}, "
            f"{ai_message} "
            f"Please share your suggestions at "
            f"{SUPPORT_EMAIL}. "
            f"Your feedback helps us improve "
            f"Just Cricket."
        )


    else:

        final_reply = (
            f"Hi {author_name}, "
            f"{ai_message} "
            f"Please contact us at "
            f"{SUPPORT_EMAIL} "
            f"with more details. "
            f"Your feedback helps us improve "
            f"Just Cricket."
        )


    # --------------------------------------------------------
    # Final cleanup
    # --------------------------------------------------------

    final_reply = " ".join(
        final_reply.split()
    )


    return final_reply