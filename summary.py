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
def summarize(posts,posts_limit,longer_summary=False):
    posts = posts.drop_duplicates(subset=["post_id"])
    texts = posts["body"].dropna().astype(str).str.strip()
    texts = texts[~texts.isin(["", "[removed]", "[deleted]"])]
    df = texts.sample(min(posts_limit, len(texts)), random_state=42).tolist()
    result = summarize_posts(df,longer_summary)
    return result

def generate_comparison_summary(summaries,labels):
    content = "\n\n".join( f"{label} : {summary}" for label,summary in zip(labels, summaries) )
    COMPARISON_PROMPT = """You are given two summaries: one of Pakistani developer subreddits and one of Global developer subreddits. Write one paragraph of 200-250 words comparing what the two groups are saying. Attribute views ("Pakistani developers are saying", "developers on other global subreddits feel). Cover shared concerns first, then differences. Do not claim a difference just because one summary does not mention a topic. Use only information from the summaries."""
    PREFILL = "Both Pakistani developers and developers globally are"

    messages = [
        {
            "role": "system",
            "content": COMPARISON_PROMPT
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
        do_sample=False,
        max_new_tokens=500
    )
    text = output[0]["generated_text"][-1]["content"]
    return " ".join(text.split())

def generate_summary(posts, final=False, longer_summary=False):
    para_length = '500' if longer_summary else '250-300'
    # Format individual posts
    label = "SUMMARY" if final else "POST"
    content = "\n\n".join(f"{label} {i+1}:\n{p}" for i, p in enumerate(posts))
    content += "\n\nNow write one paragraph describing what these developers are saying."


    BATCH_PROMPT = """You report what people are saying on the Reddit communities.

    Write one paragraph of 150-200 words about the posts you are given. Every claim is a user's opinion or experience, not a fact, so attribute it: "developers are saying", "some users feel", "one poster shared", "others disagree".

    Cover what people are talking about, what worries them, what they are asking for and where they disagree. Keep concrete details such as technologies, salaries, companies and cities when the posts mention them. Use only information from the posts."""

    FINAL_PROMPT = f"""You are given several summaries of discussions on reddit communities.

    Merge them into one paragraph of {para_length} words about what developers there are saying. Keep attributing views to them: "developers are saying", "many feel", "some argue", "others disagree".

    Start with the most common topics, then move to less common views and disagreements. Mention each idea once. Use only information from the summaries, and keep concrete details."""

    PREFILL = "Developers on these subreddits are"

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
        max_new_tokens=500,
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


def summarize_posts(posts,longer_summary=False):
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
        final=True,
        longer_summary= longer_summary
    )

#first graph summary
# subreddits = ['r/developersPak', 'r/PakistaniDevs']
# posts = load_posts(subreddits)
# posts = posts.drop_duplicates(subset=["post_id"])
# texts = posts["body"].dropna().astype(str).str.strip()
# texts = texts[~texts.isin(["", "[removed]", "[deleted]"])]
# df = texts.sample(min(500, len(texts)), random_state=42).tolist()
# result = summarize_posts(df)
pk_subreddits = ['r/developersPak', 'r/PakistaniDevs']
posts = load_posts(pk_subreddits)
pk_summary_short = summarize(posts,500)
summary_db = {
                "summary_type" : "overview",
                "keyword" : "",
                "subreddits" : ", ".join(pk_subreddits),
                "sample_size" : 500,
                "model" : summarizer.model,
                "body" : pk_summary_short
                }
save_summary(summary_db)

pk_summary_long = summarize(posts,500,longer_summary=True)
global_subreddits = ['r/cscareers', 'r/ExperiencedDevs']
posts = load_fetchlayer_posts(global_subreddits)
global_summary_long = summarize(posts,400,longer_summary=True)
comparison_summaries = [pk_summary_long,global_summary_long]
comparison_summaries_labels = ['Pakistani Developers', 'Global Developers']
pk_global_comparison_summary = generate_comparison_summary(comparison_summaries,comparison_summaries_labels)
summary_db = {
                "summary_type" : "comparison",
                "keyword" : "",
                "subreddits" : ", ".join(pk_subreddits + global_subreddits),
                "sample_size" : 400,
                "model" : summarizer.model,
                "body" : pk_global_comparison_summary
                }
save_summary(summary_db)

posts = load_posts(['r/developersPak', 'r/PakistaniDevs'])
for keyword in posts["keyword"].unique():
    keyword_posts = posts[posts['keyword'] == keyword]
    keyword_summary = summarize(keyword_posts,100)
    summary_db = {
                "summary_type" : "keyword",
                "keyword" : keyword,
                "subreddits" : ", ".join(['r/developersPak', 'r/PakistaniDevs']),
                "sample_size" : 100,
                "model" : summarizer.model,
                "body" : keyword_summary
                }
    save_summary(summary_db)
