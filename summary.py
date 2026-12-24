from transformers import pipeline
import torch
import pandas as pd
from database import * 

summarizer = pipeline(
    "text-generation",
    model="Qwen/Qwen2.5-1.5B-Instruct",
    dtype=torch.float16,
    device="mps"
)


def generate_summary(posts, final=False):
    # Format individual posts
    formatted_posts = "\n\n".join(
        f"POST {i+1}:\n{post}"
        for i, post in enumerate(posts)
    )

    if final:
        instruction = """
        You are an analyst writing an overview of Reddit discussions.

        Combine the provided summaries into ONE cohesive paragraph of about 250-300 words.

        STRICT FORMATTING RULES:
        1. The entire response must be a single paragraph.
        2. Use continuous prose with naturally connected sentences.
        3. Never use bullet points, numbered lists, headings,
        subheadings, or line breaks.
        4. Never present observations as separate points.
        5. Do not use labels such as "Main concerns:" or
        "Positive opinions:".
        6. Return only the paragraph.

        Write an analytical overview that explains the dominant
        opinions, recurring concerns, and disagreements within
        the discussions. Connect these observations naturally
        rather than describing them as separate items.

        Avoid repetition and do not introduce unsupported claims.
        """
    else:
        instruction = """
        You are a Reddit discussion analyst.

        Your task is to summarize the provided Reddit posts in about 150-200 words.

        OUTPUT FORMAT REQUIREMENTS (STRICT):
        - Output MUST be exactly ONE paragraph.
        - Write continuous prose consisting of complete sentences.
        - Do NOT use bullet points, numbered lists, headings,
        subheadings, or line breaks.
        - Do NOT introduce separate points using labels.
        - Do NOT format the response as a list.

        CONTENT:
        Describe the main discussion, recurring opinions,
        concerns, and contrasting viewpoints expressed by users.
        Connect related ideas naturally into a flowing paragraph.
        Only include information supported by the posts.

        Return ONLY the paragraph. No introduction or conclusion
        outside the paragraph.
        """

    messages = [
        {
            "role": "system",
            "content": instruction
        },
        {
            "role": "user",
            "content": formatted_posts
        }
    ]

    output = summarizer(
        messages,
        max_new_tokens=500 if final else 350,
        do_sample=False
    )

    return output[0]["generated_text"][-1]["content"]



def create_batches(posts, max_tokens=2500):
    tokenizer = summarizer.tokenizer

    batches = []
    current_batch = []
    
    for i,post in enumerate(posts):
        candidate = current_batch + [post]

        # Count tokens in the actual chat prompt
        messages = [
            {
                "role": "system",
                "content": "Summarize these Reddit posts."
            },
            {
                "role": "user",
                "content": "\n\n".join(candidate)
            }
        ]

        encoded = len(
            tokenizer.apply_chat_template(
                messages,
                tokenize=True,
                add_generation_prompt=True,
                return_dict=True
            )
        )
        token_count = len(encoded["input_ids"])

        print("Input tokens:", token_count)
        if token_count > max_tokens and current_batch:
            print(f"token max reached on post {i}")
            batches.append(current_batch)
            current_batch = [post]
        else:
            current_batch = candidate

    if current_batch:
        batches.append(current_batch)
    print(f' number of posts in current batch is: {len(current_batch)}')
    return batches


def summarize_posts(posts):
    batches = create_batches(posts)

    # Stage 1: Summarize each batch
    batch_summaries = []

    for i, batch in enumerate(batches):
        print(f"Summarizing batch {i+1}/{len(batches)}")

        summary = generate_summary(batch)
        batch_summaries.append(summary)

    # Stage 2: Combine batch summaries
    if len(batch_summaries) == 1:
        return batch_summaries[0]

    print("Generating final summary...")

    return generate_summary(
        batch_summaries,
        final=True
    )


subreddits = ['r/developersPak', 'r/PakistaniDevs']
posts = load_posts(subreddits)
posts = posts.drop_duplicates(subset=["post_id"])
texts = posts["body"].dropna().astype(str).str.strip()
texts = texts[~texts.isin(["", "[removed]", "[deleted]"])]
df = texts.sample(min(100, len(texts)), random_state=42).tolist()

df = posts['body'].sample(100)
# df = df.to_list()
# print(df)

result = summarize_posts(df)
print(result)