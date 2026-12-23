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



def create_batches(posts, max_tokens=5000):
    tokenizer = summarizer.tokenizer

    batches = []
    current_batch = []
    
    for post in posts:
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

        token_count = len(
            tokenizer.apply_chat_template(
                messages,
                tokenize=True,
                add_generation_prompt=True
            )
        )

        if token_count > max_tokens and current_batch:
            batches.append(current_batch)
            current_batch = [post]
        else:
            current_batch = candidate

    if current_batch:
        batches.append(current_batch)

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


# Example
# posts = [
#     '''I jumped into the tech scene at 28 and I'm now 31, all without a computer science degree. Back then, I was reassured that it wasn't necessary and that a bootcamp would suffice.
# What a joke that turned out to be. I'm still searching for a job, and now it seems like everyone is demanding a CS degree. I even asked here if it was acceptable to stretch the truth on my resume, and the response was pretty harsh, "we don't want folks like you."
# It's shocking how the narrative shifted from "just learn to code and you'll find work" to "we don't have room for candidates without a CS degree who haven't put in the effort."
# A big shoutout to all the bootcamps that, in a last-ditch effort to cash in, misled so many of us when they realized their programs were losing value. It's a real privilege to be part of that group ''',
#     '''I've never posted anything about AI over the years, but I've watched all the changes and listened to a lot of opinions, so I thought I'd add my two cents.
# AI is really good, or is getting really good, at solving something that is already solved somewhere by someone. This falls into the picture for most of what software developers do, whether it's frontend, game development, desktop apps, or backend/server side. They're mostly doing high-level logic changes on the same underlying technical design.
# It used to be: understand requirements, design, implement, test, review, deploy and maintain, and all of this can be done by AI and a non-technical person. I also think AI would be more aware of how to decide these trade-offs in design and performance practices, and of asking and communicating with the creator about what's possible and needed for that kind of business requirement.
# So what do CS people do? I think the value of a PhD would increase, since research and development in software is still needed: people who come up with new software designs and new technical ideas, and who understand edge cases and bottlenecks of infra. But honestly even that is changing fast. We might come up with something completely new, like a new language, a new OS, or a new architecture, with the help of AI accelerating prototyping and research, that is completely different from all the tools we are using today.
# TL;DR of my take is that people who are at the top of the game will survive this transitional era and the future.
# And about myself, I have been working as a software engineer for 6 years now and a non-stop enthusiastic learner in this field. Honestly, I feel for my generation and newcomers. We are the unluckiest ones for not getting the results of our hard work and effort, and I guess we will carry this fear for a long time. I live in Iran and grew up in a lower-middle-class family, and I sacrificed everything for this career, hoping I could flourish and make myself and my family proud. But... today I'm struggling and trying to convince that passionate ten-year-old computer nerd to give up on his dreams and find another path.''',

#     ''' I took a career break for the past year to care for family members. Being there for them was important to me, and I made that choice knowing it would mean stepping away from work.
# Recently, I started looking for a job in tech again. I understand why employers might ask about a gap or want to know whether my skills are current. What’s frustrating is feeling that the gap itself becomes a reason to dismiss me before we’ve discussed what I can do or proceed into interview.
# Honestly, some companies might as well add “no career gaps” as a basic requirement in their job postings. It would save both of us some time.
# In one interview, I noticed a Microsoft hiring manager’s expression change as soon as I mentioned my career break. It left me feeling like the conversation had shifted from my qualifications to a judgment about my time away.
# Another experience was more explicit. I told a recruiter that I had taken time off to care for family members and that I was excited to return to tech, especially with AI moving so quickly. The recruiter asked, “Did AI help you raise the kid so you could come back to work now?”
# I never said I had a child. The question made an assumption about my family responsibilities and turned a serious decision into a joke.
# I’m not asking employers to ignore my time away or give me special treatment. Ask me about my skills, what I’ve been learning, and whether I can do the job. But please don’t assume a career gap means someone is less capable or less committed.
# Caregiving responsibilities can fall on anyone, though women often face particular pressure to balance them with their careers. People shouldn’t have to choose between being there for their families and being taken seriously when they return to work.'''
# ]
subreddits = ['r/developersPak', 'r/PakistaniDevs']
posts = load_sentiment_results(subreddits)
posts = posts.drop_duplicates(subset=["post_id"])
df = posts.sample(100)

print(df['subreddit'].to_string())
result = summarize_posts(df)

