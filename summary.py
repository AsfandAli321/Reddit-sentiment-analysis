from transformers import pipeline
import torch

summarizer = pipeline(
    "text-generation",
    model="Qwen/Qwen2.5-1.5B-Instruct",
    torch_dtype=torch.float16,
    device="mps"  # Uses Apple Silicon GPU for much faster inference
)

post_text = """I remember in the early 2000s reading a book called "My Job Went to India and All I Got Was This Lousy Book." On the cover, the author, Chad Fowler, had an Indian guy holding a sign that read, "Will code for food." Fowler described how software development jobs were moving to India at the time, and the challenges people in the US were facing with that transition: time zones, language barriers, cultural differences, and communication bottlenecks. We are in the exact same situation today with AI. If there is one thing AI is very good at, it is writing code. It can generate thousands of lines of syntax in seconds. Generating code has never been easier. But one of Fowler's core arguments, in a book that is now almost 20 years old, was that outsourcing syntax writing to entities who do not understand the architecture, the design, and the culture of the organization creates a set of secondary challenges. Writing software is not just churning out syntax. It requires a mental model and a deep understanding of what you are actually building. The exact same rule applies to AI agents. If you simply prompt an AI agent to build something without giving it a clear architecture, specific requirements, and deterministic guardrails, the agent will probably produce something. But who knows what you have actually built? It is not surprising that people who "vibe code" entire projects often either fail to finish them or abandon them completely because the codebase becomes impossible to maintain. That is the ultimate trap of vibe coding: maintainability. So yes, AI will write more and more of the code from now on. That code will become cheaper and cheaper to produce. But what will not go away, and what will actually become significantly more valuable, is the person who knows how to build systems structurally. The person who understands the architecture. The person who can see the entire system in their head before asking the AI to build it. AI is replacing the person writing the syntax. I am not convinced it will ever replace the person who knows what should be built in the first place."""

messages = [
    {
        "role": "system",
        "content": "Summarize the following social media post."
    },
    {
        "role": "user",
        "content": post_text
    }
]

output = summarizer(messages, max_new_tokens=100, do_sample=False)
print(output[0]["generated_text"][-1]["content"])
