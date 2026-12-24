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
    label = "SUMMARY" if final else "POST"
    content = "\n\n".join(f"{label} {i+1}:\n{p}" for i, p in enumerate(posts))
    content += "\n\nNow write one paragraph describing what these developers are saying."

    # if final:
    #     instruction = """
    #     You are an analyst writing an overview of Reddit discussions.

    #     Combine the provided summaries into ONE cohesive paragraph of about 250-300 words.

    #     STRICT FORMATTING RULES:
    #     1. The entire response must be a single paragraph.
    #     2. Use continuous prose with naturally connected sentences.
    #     3. Never use bullet points, numbered lists, headings,
    #     subheadings, or line breaks.
    #     4. Never present observations as separate points.
    #     5. Do not use labels such as "Main concerns:" or
    #     "Positive opinions:".
    #     6. Return only the paragraph.

    #     Write an analytical overview that explains the dominant
    #     opinions, recurring concerns, and disagreements within
    #     the discussions. Connect these observations naturally
    #     rather than describing them as separate items.

    #     Avoid repetition and do not introduce unsupported claims.
    #     """
    # else:
    #     instruction = """
    #     You are a Reddit discussion analyst.

    #     Your task is to summarize the provided Reddit posts in about 150-200 words.

    #     OUTPUT FORMAT REQUIREMENTS (STRICT):
    #     - Output MUST be exactly ONE paragraph.
    #     - Write continuous prose consisting of complete sentences.
    #     - Do NOT use bullet points, numbered lists, headings,
    #     subheadings, or line breaks.
    #     - Do NOT introduce separate points using labels.
    #     - Do NOT format the response as a list.

    #     CONTENT:
    #     Describe the main discussion, recurring opinions,
    #     concerns, and contrasting viewpoints expressed by users.
    #     Connect related ideas naturally into a flowing paragraph.
    #     Only include information supported by the posts.

    #     Return ONLY the paragraph. No introduction or conclusion
    #     outside the paragraph.
    #     """
    BATCH_PROMPT = """You report what people are saying on the Reddit communities r/developersPak and r/PakistaniDevs.

    Write one paragraph of 150-200 words about the posts you are given. Every claim is a user's opinion or experience, not a fact, so attribute it: "developers are saying", "some users feel", "one poster shared", "others disagree".

    Cover what people are talking about, what worries them, what they are asking for and where they disagree. Keep concrete details such as technologies, salaries, companies and cities when the posts mention them. Use only information from the posts."""

    FINAL_PROMPT = """You are given several summaries of discussions on r/developersPak and r/PakistaniDevs.

    Merge them into one paragraph of 250-300 words about what developers there are saying. Keep attributing views to them: "developers are saying", "many feel", "some argue", "others disagree".

    Start with the most common topics, then move to less common views and disagreements. Mention each idea once. Use only information from the summaries, and keep concrete details."""

    PREFILL = "Developers on r/developersPak and r/PakistaniDevs are"

    messages = [
        {
            "role": "system",
            "content": FINAL_PROMPT if final else BATCH_PROMPT
        },
        {
            "role": "user",
            "content": content
        },
        {   "role": "assistant",
            "content": PREFILL
        }
    ]

    output = summarizer(
        messages,
        max_new_tokens=500 if final else 350,
        do_sample=False
    )

    #Splitting the returned summary on all white spaces, including new lines and and joining them with a single space to ensure the summary
    #is in a single paragraph.
    text = output[0]["generated_text"][-1]["content"]
    return " ".join(text.split())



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

        encoded = tokenizer.apply_chat_template(
                messages,
                tokenize=True,
                add_generation_prompt=True,
                return_dict=True
        
        )
        token_count = len(encoded["input_ids"])

        # print("Input tokens:", token_count)
        if token_count > max_tokens and current_batch:
            print(f"token max reached on post {i}")
            batches.append(current_batch)
            current_batch = [post]
        else:
            current_batch = candidate

    if current_batch:
        batches.append(current_batch)
    # print(f' number of posts in current batch is: {len(current_batch)}')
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
df = texts.sample(min(500, len(texts)), random_state=42).tolist()

# df = posts['body'].sample(100)
# df = df.to_list()
# print(df)

result = summarize_posts(df)
print(result)